"""Developer checks for the assembled portable application, without model weights.

This validates GUI layout, encoders and camera/export integration. It is not a
claim that SHARP inference or CUDA rendering has been run on a build server.
"""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import subprocess
import tempfile
import time
import traceback

import customtkinter as ctk
import numpy as np
from PIL import Image

from . import __version__
from .depth_export import save_depth_png
from .export_options import WiggleOptions
from .settings import save_settings, load_settings
from .wiggle_export import export_wiggle, ffmpeg_path


def _settle(widget):
    for _ in range(15):
        widget.update()
        time.sleep(0.02)


def _check_children(parent):
    for child in parent.winfo_children():
        root = parent.winfo_toplevel()
        if child is getattr(root, 'main_scrollbar', None) and not child.winfo_ismapped():
            # grid_remove leaves the previous geometry on an unneeded scrollbar.
            assert root.main_area.winfo_height() <= root.main_canvas.winfo_height() + 2
            continue
        if child.__class__.__name__ == 'CTkButton' and child._text_label is not None:
            assert child._text_label.winfo_reqwidth() <= child._text_label.winfo_width(), ('button text clipped',str(child))
        if child.__class__.__name__.startswith('CTk'):
            assert child.winfo_x() >= -2 and child.winfo_y() >= -2, ('control origin', str(child))
            assert child.winfo_x() + child.winfo_width() <= parent.winfo_width() + 2, ('control width', str(child), child.winfo_x(), child.winfo_width(), parent.winfo_width())
            if child is getattr(root, 'main_area', None) and root.main_scrollbar.winfo_ismapped():
                # This is the one vertically scrollable canvas window. Its
                # controls must fit it and its full extent must be reachable.
                assert parent is root.main_canvas
                assert parent.bbox(root.main_window) == (0,0,parent.winfo_width(),child.winfo_height())
                assert tuple(map(int,parent.cget('scrollregion').split())) == parent.bbox(root.main_window)
                assert 0 < parent.yview()[1] < 1
            else:
                assert child.winfo_y() + child.winfo_height() <= parent.winfo_height() + 2, ('control height', str(child), child.winfo_y(), child.winfo_height(), parent.winfo_height())
        _check_children(child)


def _layout_geometry(parent):
    result = {}
    for child in parent.winfo_children():
        if child.__class__.__name__.startswith('CTk'):
            result[str(child)] = (child.winfo_x(),child.winfo_y(),
                                  child.winfo_width(),child.winfo_height())
        result.update(_layout_geometry(child))
    return result


def _assert_layout_unchanged(app, expected):
    _settle(app)
    actual = _layout_geometry(app)
    changed = [(key,value,actual.get(key)) for key,value in expected.items()
               if actual.get(key) != value]
    assert not changed, ('layout moved during state change',changed)


def _screenshot(widget, path):
    import sys
    if sys.platform == 'win32':
        import ctypes
        from ctypes import wintypes
        user = ctypes.windll.user32
        user.GetParent.restype = wintypes.HWND
        user.GetParent.argtypes = [wintypes.HWND]
        hwnd = user.GetParent(widget.winfo_id()) or widget.winfo_id()
        gdi = ctypes.windll.gdi32
        user.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
        user.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
        gdi.GetDIBits.argtypes = [wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        gdi.DeleteObject.argtypes = [wintypes.HGDIOBJ]
        gdi.DeleteDC.argtypes = [wintypes.HDC]
        user.GetWindowDC.restype = wintypes.HDC
        user.GetWindowDC.argtypes = [wintypes.HWND]
        gdi.CreateCompatibleDC.restype = wintypes.HDC
        gdi.CreateCompatibleDC.argtypes = [wintypes.HDC]
        gdi.CreateCompatibleBitmap.restype = wintypes.HBITMAP
        gdi.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
        gdi.SelectObject.restype = wintypes.HGDIOBJ
        gdi.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
        class Header(ctypes.Structure):
            _fields_ = [('size',wintypes.DWORD),('width',wintypes.LONG),('height',wintypes.LONG),
                        ('planes',wintypes.WORD),('bits',wintypes.WORD),('compression',wintypes.DWORD),
                        ('sizeimage',wintypes.DWORD),('x',wintypes.LONG),('y',wintypes.LONG),
                        ('used',wintypes.DWORD),('important',wintypes.DWORD)]
        rectangle = wintypes.RECT()
        user.GetWindowRect(hwnd,ctypes.byref(rectangle))
        width,height=rectangle.right-rectangle.left,rectangle.bottom-rectangle.top
        hdc=user.GetWindowDC(hwnd)
        memory=gdi.CreateCompatibleDC(hdc)
        bitmap=gdi.CreateCompatibleBitmap(hdc,width,height)
        previous=gdi.SelectObject(memory,bitmap)
        try:
            assert user.PrintWindow(hwnd,memory,2), 'PrintWindow failed'
            header=Header(ctypes.sizeof(Header),width,-height,1,32,0,width*height*4,0,0,0,0)
            pixels=ctypes.create_string_buffer(width*height*4)
            gdi.SelectObject(memory,previous)
            assert gdi.GetDIBits(memory,bitmap,0,height,pixels,ctypes.byref(header),0)==height
            Image.frombytes('RGB',(width,height),pixels.raw,'raw','BGRX').save(path)
        finally:
            gdi.SelectObject(memory,previous)
            gdi.DeleteObject(bitmap)
            gdi.DeleteDC(memory)
            user.ReleaseDC(hwnd,hdc)
    else:
        from PIL import ImageGrab
        x, y = widget.winfo_rootx(), widget.winfo_rooty()
        ImageGrab.grab(bbox=(x, y, x+widget.winfo_width(), y+widget.winfo_height())).save(path)


def _main_screenshot(app, path):
    # Hosted Windows desktops can be fixed at 1024x768. Tk does not paint the
    # off-screen canvas area, even for PrintWindow. Capture a temporarily scaled
    # view; all layout checks still run at their requested 100/125/150% scale.
    scale = min(1.0, (app.winfo_screenwidth()-24)/app.winfo_width(),
                (app.winfo_screenheight()-90)/app.winfo_height())
    try:
        ctk.set_widget_scaling(scale)
        ctk.set_window_scaling(scale)
        app.geometry('+0+0')
        _settle(app)
        _check_children(app)
        _screenshot(app,path)
    finally:
        ctk.set_widget_scaling(1.0)
        ctk.set_window_scaling(1.0)
        _settle(app)



def check_opening(window, icon_path):
    """Check the opening frame and repeat after CTk's delayed icon timer."""
    import sys
    if sys.platform != 'win32':
        return
    import ctypes
    from ctypes import wintypes
    import tkinter as tk

    user = ctypes.windll.user32
    gdi = ctypes.windll.gdi32
    class IconInfo(ctypes.Structure):
        _fields_ = [('icon', wintypes.BOOL), ('x', wintypes.DWORD), ('y', wintypes.DWORD),
                    ('mask', wintypes.HBITMAP), ('color', wintypes.HBITMAP)]
    user.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user.SendMessageW.restype = ctypes.c_ssize_t
    user.GetIconInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(IconInfo)]
    gdi.GetBitmapBits.argtypes = [wintypes.HBITMAP, wintypes.LONG, ctypes.c_void_p]
    gdi.DeleteObject.argtypes = [wintypes.HANDLE]

    def pixels(widget, size):
        frame = int(str(widget.tk.call('wm', 'frame', widget)), 0)
        handle = user.SendMessageW(frame, 0x7f, size, 0)  # WM_GETICON
        info = IconInfo()
        assert handle and user.GetIconInfo(handle, ctypes.byref(info)), 'Missing window icon'
        try:
            count = gdi.GetBitmapBits(info.color, 0, None)
            assert count > 0
            bits = ctypes.create_string_buffer(count)
            assert gdi.GetBitmapBits(info.color, count, bits) == count
            return bits.raw
        finally:
            gdi.DeleteObject(info.color)
            gdi.DeleteObject(info.mask)

    window.update_idletasks()
    first_geometry = window.geometry()
    first_icons = [pixels(window, i) for i in (0, 1)]
    reference = tk.Toplevel(window.master)
    reference.withdraw()
    try:
        reference.iconbitmap(str(icon_path))
        assert first_icons == [pixels(reference, i) for i in (0, 1)], 'Wrong opening icon'
    finally:
        reference.destroy()
    elapsed = tk.BooleanVar(window, False)
    window.after(350, lambda: elapsed.set(True))
    window.wait_variable(elapsed)
    assert window.geometry() == first_geometry, (window.geometry(), first_geometry)
    assert [pixels(window, i) for i in (0, 1)] == first_icons, 'Icon changed after opening'


def run(output_dir: Path) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir/'failure.txt').unlink(missing_ok=True)
    (output_dir/'report.json').unlink(missing_ok=True)
    try:
        report = _run_checks(output_dir)
        (output_dir/'report.json').write_text(json.dumps(report, indent=2),encoding='utf-8')
        return 0
    except BaseException:
        (output_dir/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
        return 1


def _check_gui(output_dir):
    from .gui import SplatTriciaApp
    from .wiggle_dialog import WiggleDialog
    from .theme import BG_MAIN, TEXT_DISABLED
    layouts = []
    for locale in ('de', 'en'):
        for scale in (1.0, 1.25, 1.5):
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                import sys
                import shutil
                install = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parents[2]
                (root / 'assets').mkdir()
                shutil.copyfile(install / 'assets/splattricia.ico', root / 'assets/splattricia.ico')
                save_settings(root/'settings.json', {'language':locale})
                ctk.set_widget_scaling(scale)
                ctk.set_window_scaling(scale)
                app = SplatTriciaApp(root)
                try:
                    _settle(app)
                    assert app.wiggle_button.cget('state') == 'disabled'
                    _check_children(app)
                    initial_geometry = _layout_geometry(app)
                    app.save_cross.set(True)
                    app.gray_anaglyph.set(True)
                    app._save_paths()
                    saved_outputs = load_settings(root/'settings.json')
                    assert saved_outputs['save_cross'] and saved_outputs['gray_anaglyph']
                    app.save_wiggle_check.toggle()
                    assert app.wiggle_button.cget('state') == 'normal'
                    _assert_layout_unchanged(app,initial_geometry)
                    app.save_wiggle_check.toggle()
                    _assert_layout_unchanged(app,initial_geometry)
                    app.save_wiggle_check.toggle()
                    _assert_layout_unchanged(app,initial_geometry)
                    if scale == 1.0:
                        _main_screenshot(app, output_dir/f'gui-{locale}.png')
                    def apply(options):
                        app.wiggle_options = options
                        app._save_paths()
                    dialog = WiggleDialog(app, app.wiggle_options, apply)
                    try:
                        check_opening(dialog, root / 'assets/splattricia.ico')
                        _settle(app)
                        cancel, accept = dialog.cancel_button, dialog.apply_button
                        assert cancel.winfo_rootx() + cancel.winfo_width() <= accept.winfo_rootx()
                        assert cancel.tk_focusNext() == accept
                        # DialogButton derives the style name from its palette.
                        # Test the rendered state rules, including pointer + focus.
                        from tkinter import ttk
                        styles = ttk.Style(dialog)
                        for button in (cancel, accept):
                            style = button.cget("style")
                            assert styles.lookup(style, "foreground") == "#f2f2f2"
                            assert styles.lookup(style, "bordercolor", ("active",)) == "#9c7c38"
                            assert styles.lookup(style, "bordercolor", ("focus",)) == "#c6a95e"
                            assert styles.lookup(style, "bordercolor", ("active","focus","user1")) == "#9c7c38"
                        assert set(dialog.formats)=={'mp4','gif','avif','png'}
                        assert dialog.format_menu.cget('values')==list(dialog.formats.values())
                        assert dialog.cget('fg_color') == BG_MAIN
                        _check_children(dialog)
                        assert dialog.size_menu.cget('values') == ['720','1080','2160']
                        assert dialog.cycles.cget('state')=='normal' and dialog.cycles.get()=='5'
                        dialog.cycles.delete(0, 'end'); dialog.cycles.insert(0, '1')
                        dialog.size_menu.set('720')
                        if scale == 1.0:
                            _screenshot(dialog, output_dir/f'wiggle-{locale}.png')
                        dialog.fps_menu.set('60')
                        for choice in ('AVIF',):
                            dialog.format_menu.set(choice)
                            dialog._format_changed(choice)
                            assert dialog.cycles.cget('state')=='disabled' and dialog.cycles.get()=='1'
                            assert dialog.size_menu.get() == '1080'
                            assert dialog.fps_menu.get() == '30'
                            assert dialog.size_menu.cget('values') == ['720','1080','2160']
                            dialog.size_menu.set('2160'); dialog.fps_menu.set('60')
                            _settle(app)
                            _check_children(dialog)
                            if scale == 1.0:
                                _screenshot(dialog, output_dir/f'wiggle-{choice}-{locale}.png')
                        dialog._format_changed('GIF')
                        assert dialog.fps_menu.cget('values') == ['10','15','20','25']
                        assert dialog.fps_menu.get() == '15'
                        dialog.fps_menu.set('25')
                        dialog.size_menu.set('640')
                        dialog._save()
                    finally:
                        if dialog.winfo_exists():
                            dialog.destroy()
                    _settle(app)
                    saved = WiggleOptions.from_settings(load_settings(root/'settings.json')['wiggle'])
                    assert saved.format == 'gif' and saved.gif_fps == 25 and saved.video_fps == 60
                    assert saved.video_cycles == 1
                    assert saved.video_height == 720
                    assert saved.avif_height == 2160
                    assert saved.avif_fps == 60
                    # Exercise the actual Start callback without SHARP/model
                    # execution. Placeholders live only in this disposable root.
                    (root/'models').mkdir()
                    (root/'models/sharp_2572gikvuh.pt').write_bytes(b'GUI test placeholder')
                    (root/'input.png').write_bytes(b'GUI test placeholder')
                    app.input_file.set(str(root/'input.png'))
                    app._processing_worker = lambda *args: None
                    before_start = _layout_geometry(app)
                    app.start_button.invoke()
                    assert app.is_running
                    _assert_layout_unchanged(app,before_start)
                    app.status_text.set('Processing / ' + 'long_filename_' * 30 + '.jpg')
                    _assert_layout_unchanged(app,before_start)
                    assert app.save_wiggle_check.cget('state') == 'disabled'
                    assert app.save_cross_check.cget('state') == 'disabled'
                    assert app.gray_anaglyph_check.cget('state') == 'disabled'
                    assert app.wiggle_button.cget('state') == 'disabled'
                    app.is_running = False
                    app._set_processing_controls(False)
                    _assert_layout_unchanged(app,before_start)
                    assert app.wiggle_button.cget('state') == 'normal'
                    # Existing slider values and mutual locks retain their defaults.
                    assert app.deviation.get() == 20 and app.window_position.get() == 100
                    assert app.window_backshift_slider.cget('state') == 'normal'
                    assert not app.error_log_lines, app.error_log_lines
                    layouts.append({'locale':locale,'scale':scale,'width':app.winfo_width(),'height':app.winfo_height()})
                    app.geometry('1200x880')
                    _settle(app)
                    _check_children(app)
                finally:
                    app.destroy()
    ctk.set_widget_scaling(1.0)
    ctk.set_window_scaling(1.0)
    return layouts


def _run_checks(output_dir):
    import splattricia.gui as gui
    layouts = _check_gui(output_dir)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        def view(weight):
            rgb = np.zeros((47,64,3),dtype=np.uint8)
            rgb[...,1] = np.arange(64,dtype=np.uint8)*4
            rgb[:,round(weight*50):round(weight*50)+10,0] = 255
            return rgb
        for fps in (30,60):
            options = WiggleOptions(video_fps=fps,cycle_seconds=.5)
            path = work/f'video-{fps}.mp4'
            export_wiggle(view,(64,47),options,path,work/'_temp')
            decoded = subprocess.run([ffmpeg_path(),'-hide_banner','-loglevel','error','-i',str(path),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],capture_output=True,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            assert len(decoded.stdout) == options.frame_count*5*64*48*3
        for fps in (10,15,20,25):
            options = WiggleOptions(format='gif',gif_fps=fps,cycle_seconds=1)
            path = work/f'animation-{fps}.gif'
            export_wiggle(view,(64,47),options,path,work/'_temp')
            with Image.open(path) as image:
                assert image.info['loop']==0
                duration=0
                for frame_index in range(image.n_frames):
                    image.seek(frame_index)
                    duration+=image.info['duration']
                assert duration==1000
        from .animation_checks import check_animation
        animated_checks = []
        for kind in ('avif',):
            for fps in (30,60):
                options = WiggleOptions(format=kind,cycle_seconds=1,**{kind+'_fps':fps})
                path = output_dir/f'animation-{fps}.{kind}'
                export_wiggle(view,(64,47),options,path,output_dir/'_temp')
                animated_checks.append(check_animation(path,(64,47),1000))
        export_wiggle(view,(64,47),WiggleOptions(format='png',cycle_seconds=1),work/'frames',work/'_temp')
        assert len(list((work/'frames').glob('*.png'))) == 30
        path = work/'depth.png'
        save_depth_png(np.array([[1.,2.,4.]]),np.ones((1,3)),path)
        with Image.open(path) as image:
            assert np.asarray(image).tolist()==[[65535,21845,0]]
    _check_cross_render()
    return {'cross_view':True, 'version':__version__,'application_code':str(Path(gui.__file__).resolve()),
            'gui_layouts':layouts,'layout_transitions':'wiggle on/off, Start, busy, long status, idle',
            'animated_images':animated_checks,
            'encoder_tests':'AVIF 30/60, MP4 30/60, GIF 10/15/20/25, PNG sequence, 16-bit depth PNG',
            'cuda_inference_tested':False}


def _check_cross_render():
    """Exercise the real export path with deterministic synthetic rendering."""
    from types import SimpleNamespace
    import torch
    from . import renderer as module
    originals = module.load_ply, module.GSplatRenderer, torch.cuda.synchronize, module.save_sbs_jpeg
    finished = {}
    def capture_sbs(left, right, path, quality):
        finished['left'], finished['right'] = left.copy(), right.copy()
        originals[3](left, right, path, quality)
    class Gaussians:
        mean_vectors = torch.tensor([[-.1,-.1,2.],[.1,.1,3.],[0.,0.,5.]])
        def to(self, device):
            return self
    calls = []
    class Renderer:
        def __init__(self, **kwargs):
            pass
        def to(self, device):
            return self
        def __call__(self, g, *, extrinsics, intrinsics, image_width, image_height):
            calls.append(1)
            value = .25 if len(calls) == 1 else .75
            color = torch.full((1,3,48,64),value)
            color[:,0] *= .7
            return SimpleNamespace(color=color, depth=torch.full((1,1,48,64),3.), alpha=torch.ones(1,1,48,64))
    try:
        module.save_sbs_jpeg = capture_sbs
        module.load_ply = lambda path: (Gaussians(), SimpleNamespace(resolution_px=(64,48),focal_length_px=50.,color_space='sRGB'))
        module.GSplatRenderer = Renderer
        torch.cuda.synchronize = lambda:None
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            module.render_ply_to_outputs(ply_path=root/'test.ply', sbs_path=root/'sbs.jpg',
                anaglyph_path=root/'anaglyph.jpg', cross_path=root/'cross.jpg', device=torch.device('cpu'),
                deviation_permille=20, window_position_percent=100, window_back_permille=0,
                float_left_permille=10, float_right_permille=0, float_top_permille=0, float_bottom_permille=0,
                gray_anaglyph=True, jpeg_quality_sbs=95, jpeg_quality_anaglyph=90)
            with Image.open(root/'sbs.jpg') as image:
                sbs = np.asarray(image)
            with Image.open(root/'cross.jpg') as image:
                cross = np.asarray(image)
            assert sbs.shape == cross.shape == (48,128,3)
            reference = root/'expected-cross.jpg'
            Image.fromarray(np.concatenate([finished['right'], finished['left']], axis=1)).save(
                reference, quality=90, subsampling=0)
            with Image.open(reference) as expected, Image.open(root/'cross.jpg') as actual:
                assert actual.quantization == expected.quantization
                np.testing.assert_array_equal(np.asarray(actual), np.asarray(expected))
                from PIL import JpegImagePlugin
                assert JpegImagePlugin.get_sampling(actual) == 0
    finally:
        module.load_ply, module.GSplatRenderer, torch.cuda.synchronize, module.save_sbs_jpeg = originals
