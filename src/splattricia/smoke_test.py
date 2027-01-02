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
            frame = Image.frombytes('RGB',(width,height),pixels.raw,'raw','BGRX')
            if path is None:
                return frame, rectangle.left, rectangle.top
            frame.save(path)
        finally:
            gdi.SelectObject(memory,previous)
            gdi.DeleteObject(bitmap)
            gdi.DeleteDC(memory)
            user.ReleaseDC(hwnd,hdc)
    else:
        from PIL import ImageGrab
        x, y = widget.winfo_rootx(), widget.winfo_rooty()
        frame = ImageGrab.grab(bbox=(x, y, x+widget.winfo_width(), y+widget.winfo_height()))
        if path is None:
            return frame.convert("RGB"), x, y
        frame.save(path)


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


def _check_action(button, edge, fill, ink):
    canvas = button._canvas
    frame, = canvas.find_withtag('standard04')
    assert canvas.itemcget(frame, 'outline').lower() == edge
    assert canvas.itemcget('inner_parts', 'fill').lower() == fill
    assert button._text_label.cget('fg').lower() == ink
    assert button.bindtags().count('Standard04Keys') == 1


def _check_wiggle_cancel(app, root):
    original = app.wiggle_options
    persisted = (root/'settings.json').read_bytes()
    draft = app._open_photos()
    draft.wiggle_button.invoke()
    _settle(app)
    dialog = app.grab_current()
    def enter(field, value):
        field.delete(0, 'end')
        field.insert(0, value)
    for count, duration, warning in [('0', '2', 'invalid_cycles'), ('1.5', '2', 'invalid_cycles'),
                                     ('1', '0', 'invalid_duration'), ('1', 'nan', 'invalid_duration'),
                                     ('1', '31', 'invalid_duration')]:
        enter(dialog.cycles, count)
        enter(dialog.duration, duration)
        dialog.apply_button.invoke()
        app.update()
        assert dialog.winfo_exists() and dialog.error.cget('text') == app.tr('wiggle.'+warning)
        assert app.wiggle_options == original
    enter(dialog.duration, '1,5')
    dialog.duration.focus_force()
    app.update()
    dialog.duration.event_generate('<Escape>')
    _settle(app)
    assert not dialog.winfo_exists() and app.grab_current() is draft
    draft.reset_button.invoke()
    draft.cancel_button.invoke()
    assert app.grab_current() is None and app.save_wiggle.get()
    assert app.wiggle_options == original and (root/'settings.json').read_bytes() == persisted


def _choose_wiggle(menu, value):
    # Invoke the real Tk entry. Setting the visible value bypasses its command.
    dropdown = menu._dropdown_menu
    choices = menu.cget("values")
    assert dropdown.index("end") == len(choices) - 1
    index = choices.index(value)
    assert dropdown.entrycget(index, "label").strip() == value
    dropdown.invoke(index)
    assert menu.get() == value


def _check_inactive_cycles(app, root):
    original = app.wiggle_options
    persisted = (root / "settings.json").read_bytes()
    for choice, invalid in (("GIF", ""), ("AVIF", "0"), ("PNG", "1.5")):
        draft = app._open_photos()
        draft.wiggle_button.invoke()
        _settle(app)
        dialog = app.grab_current()
        dialog.cycles.delete(0, "end")
        dialog.cycles.insert(0, invalid)
        dialog.apply_button.invoke()
        assert dialog.error.cget("text") == app.tr("wiggle.invalid_cycles")
        _choose_wiggle(dialog.format_menu, dialog.formats[choice.lower()])
        assert dialog.cycles.cget("state") == "disabled" and not dialog.error.cget("text")
        dialog.apply_button.invoke()
        _settle(app)
        assert app.grab_current() is draft and draft.wiggle.format == choice.lower()
        assert draft.wiggle.video_cycles == original.video_cycles
        draft.cancel_button.invoke()
        assert app.wiggle_options == original and (root / "settings.json").read_bytes() == persisted


def _check_dialog_edges(dialog, buttons):
    """The standard draws a tiled image, independent of clam bordercolor."""
    from tkinter import ttk
    styles = ttk.Style(dialog)
    for button in buttons:
        style = button.cget("style")
        assert styles.layout(style)[0][0] == "Standard04.normal"
        assert styles.lookup(style, "foreground") == "#f2f2f2"
        assert button.bindtags()[:2] == ("DesktopNavigation", "Standard04Keys")
    geometry = [b.winfo_geometry() for b in buttons]
    for states, color, dashed in (
            (("!focus", "!user1", "active"), (156, 124, 56), False),
            (("focus", "!user1", "!active"), (198, 169, 94), True),
            (("focus", "user1", "active"), (156, 124, 56), False)):
        undo = [b.state(states) for b in buttons]
        try:
            dialog.update_idletasks()
            frame, left, top = _screenshot(dialog, None)
            for b in buttons:
                x = b.winfo_rootx() - left
                y = b.winfo_rooty() - top
                width = b.winfo_width()
                edge = range(x + 3, x + width - 3)
                counts = [sum(frame.getpixel((px, y + offset)) == color for px in edge)
                          for offset in range(3)]
                info = (b.cget("text"), states, counts, width, x, y)
                assert len(edge) > 20, info
                if dashed:
                    assert 0 < counts[0] < len(edge) and counts[1:] == [0, 0], info
                else:
                    assert counts == [len(edge), len(edge), 0], info
            assert geometry == [b.winfo_geometry() for b in buttons]
        finally:
            for button, restore in zip(buttons, undo):
                button.state(restore)
    dialog.update_idletasks()


def _check_gui(output_dir):
    from .gui import SplatTriciaApp
    from .wiggle_dialog import WiggleDialog
    from .theme import BG_MAIN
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
                    assert not app.save_wiggle.get()
                    _check_children(app)
                    initial_geometry = _layout_geometry(app)
                    app.focus_force()
                    app.start_button._canvas.event_generate('<Leave>')
                    app.update()
                    _check_action(app.start_button, '#9c7c38', '#181818', '#c6a95e')
                    app.start_button._canvas.event_generate('<Enter>')
                    app.update()
                    _check_action(app.start_button, '#c6a95e', '#c6a95e', '#111111')
                    app.start_button._canvas.event_generate('<Leave>')
                    app.update()
                    _assert_layout_unchanged(app, initial_geometry)
                    app.save_cross.set(True)
                    app.gray_anaglyph.set(True)
                    app._save_paths()
                    saved_outputs = load_settings(root/'settings.json')
                    assert saved_outputs['save_cross'] and saved_outputs['gray_anaglyph']
                    for enabled in (True, False, True):
                        draft = app._open_photos()
                        _settle(app)
                        assert app.focus_get() is draft.sbs, (locale, scale, app.focus_get())
                        assert draft.sbs._focused and draft.sbs._canvas.find_withtag("field_edge")
                        assert "Standard04Keys" in draft.sbs.bindtags()
                        print("OUTPUT FOCUS", locale, scale, "SBS", flush=True)
                        draft.wiggle_box.invoke()
                        assert draft.wiggle_button.cget('state') == ('normal' if enabled else 'disabled')
                        draft.apply_button.invoke()
                        assert app.save_wiggle.get() == enabled
                        _assert_layout_unchanged(app, initial_geometry)
                    if scale == 1.0:
                        _main_screenshot(app, output_dir/f'gui-{locale}.png')
                    _check_wiggle_cancel(app, root)
                    _check_inactive_cycles(app, root)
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
                        _check_dialog_edges(dialog, (cancel, accept))
                        assert set(dialog.formats)=={'mp4','gif','avif','png'}
                        assert dialog.format_menu.cget('values')==list(dialog.formats.values())
                        assert dialog.cget('fg_color') == BG_MAIN
                        _check_children(dialog)
                        assert dialog.size_menu.cget('values') == ['720','1080','1440','2160']
                        assert dialog.cycles.cget('state')=='normal' and dialog.cycles.get()=='5'
                        dialog.cycles.delete(0, 'end'); dialog.cycles.insert(0, '1')
                        _choose_wiggle(dialog.size_menu, '1440')
                        _choose_wiggle(dialog.size_menu, '720')
                        if scale == 1.0:
                            _screenshot(dialog, output_dir/f'wiggle-{locale}.png')
                        dialog.duration.delete(0, 'end')
                        dialog.duration.insert(0, '1,2')
                        dialog.fps_menu.set('60')
                        for choice in ('AVIF',):
                            dialog.format_menu.set(choice)
                            dialog._format_changed(choice)
                            assert dialog.cycles.cget('state')=='disabled' and dialog.cycles.get()=='1'
                            assert dialog.size_menu.get() == '1080'
                            assert dialog.fps_menu.get() == '30'
                            assert dialog.size_menu.cget('values') == ['720','1080','1440','2160']
                            _choose_wiggle(dialog.size_menu, '1440')
                            _choose_wiggle(dialog.size_menu, '2160')
                            dialog.fps_menu.set('60')
                            _settle(app)
                            _check_children(dialog)
                            if scale == 1.0:
                                _screenshot(dialog, output_dir/f'wiggle-{choice}-{locale}.png')
                        _choose_wiggle(dialog.format_menu, dialog.formats['png'])
                        assert dialog.size_menu.get() == '1080'
                        assert dialog.size_menu.cget('values') == ['720','1080','1440','2160']
                        for value in ('720', '1440'):
                            _choose_wiggle(dialog.size_menu, value)
                            dialog._capture()
                            assert dialog.options.png_height == int(value)
                        _choose_wiggle(dialog.format_menu, 'GIF')
                        assert dialog.size_menu.get() == '800'
                        assert dialog.size_menu.cget('values') == ['512', '640', '800', '1024']
                        for value in dialog.size_menu.cget('values'):
                            _choose_wiggle(dialog.size_menu, value)
                            dialog._capture()
                            assert dialog.options.gif_long_side == int(value)
                            for dimensions in ((3840, 2160), (2160, 3840)):
                                assert max(dialog.options.output_size(*dimensions)) == int(value)
                        _choose_wiggle(dialog.size_menu, '512')
                        _choose_wiggle(dialog.format_menu, 'MP4')
                        assert dialog.size_menu.get() == '720'
                        _choose_wiggle(dialog.format_menu, 'GIF')
                        assert dialog.size_menu.get() == '512'
                        _settle(app)
                        _check_children(dialog)
                        if scale == 1.0:
                            _screenshot(dialog, output_dir/f'wiggle-GIF-{locale}.png')
                        assert dialog.fps_menu.cget('values') == ['10','15','20','25']
                        assert dialog.fps_menu.get() == '15'
                        dialog.fps_menu.set('25')
                        dialog._save()
                    finally:
                        if dialog.winfo_exists():
                            dialog.destroy()
                    _settle(app)
                    saved = WiggleOptions.from_settings(load_settings(root/'settings.json')['wiggle'])
                    assert saved.gif_long_side == 512
                    assert saved.format == 'gif' and saved.gif_fps == 25 and saved.video_fps == 60
                    assert saved.video_cycles == 1 and saved.cycle_seconds == 1.2
                    assert saved.png_height == 1440
                    assert saved.video_height == 720
                    assert saved.avif_height == 2160
                    assert saved.avif_fps == 60
                    # Exercise the actual Start callback without SHARP/model
                    # execution. Placeholders live only in this disposable root.
                    (root/'models').mkdir()
                    (root/'models/sharp_2572gikvuh.pt').write_bytes(b'GUI test placeholder')
                    (root/'input.png').write_bytes(b'GUI test placeholder')
                    app.input_file.set(str(root/'input.png'))
                    assert app.use_ply_cache.get()
                    app.use_ply_cache_check.toggle()
                    assert not app.use_ply_cache.get()
                    requests = []
                    app._processing_worker = lambda *args: requests.append(args)
                    before_start = _layout_geometry(app)
                    app.start_button.invoke()
                    assert app.is_running
                    app.worker_thread.join(timeout=2)
                    assert len(requests) == 1 and requests[0][-1] is True
                    assert app.use_ply_cache_check.cget('state') == 'disabled'
                    _check_action(app.start_button, '#333333', '#181818', '#727272')
                    assert not app.cancel_event.is_set()
                    app.cancel_button.invoke()
                    assert app.cancel_event.is_set() and app.cancel_button.cget('state') == 'disabled'
                    _assert_layout_unchanged(app,before_start)
                    app.status_text.set('Processing / ' + 'long_filename_' * 30 + '.jpg')
                    _assert_layout_unchanged(app,before_start)
                    assert app.photos_button.cget('state') == 'disabled'
                    app.is_running = False
                    app._set_processing_controls(False)
                    _assert_layout_unchanged(app,before_start)
                    assert app.photos_button.cget('state') == 'normal'
                    app.use_ply_cache_check.toggle()
                    assert app.use_ply_cache.get()
                    # Existing slider values and mutual locks retain their defaults.
                    assert app.deviation.get() == 20 and app.window_position.get() == 100
                    assert app.window_backshift_slider.cget('state') == 'normal'
                    assert not app.error_log_lines, app.error_log_lines
                    layouts.append({'locale':locale,'scale':scale,'width':app.winfo_width(),'height':app.winfo_height()})
                    app.geometry('1200x880')
                    _settle(app)
                    _check_children(app)
                finally:
                    # Each scale owns a separate Tk interpreter. Dispose of its
                    # pending callbacks before starting the next one.
                    for callback in app.tk.call('after', 'info'):
                        app.after_cancel(callback)
                    app.destroy()
    ctk.set_widget_scaling(1.0)
    ctk.set_window_scaling(1.0)
    return layouts


def _check_png_replacement():
    """Exercise the final copy, cancellation and mixed folders without a model."""
    import tempfile
    from .wiggle_export import export_wiggle, ExportCancelled

    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        output = root / "frames"
        output.mkdir()
        first = output / "000001.png"
        first.write_bytes(b"previous")
        note = output / "notes.txt"
        note.write_bytes(b"keep")
        options = WiggleOptions(format="png", cycle_seconds=0.5)

        def render(weight):
            return np.full((9, 17, 3), round(200 * weight), dtype=np.uint8)

        args = render, (17, 9), options, output, root / "_temp"
        try:
            export_wiggle(*args)
        except FileExistsError:
            pass
        else:
            raise AssertionError("Mixed folder was replaced")
        assert note.read_bytes() == b"keep" and first.read_bytes() == b"previous"
        note.unlink()
        progress = [0.0]
        try:
            export_wiggle(*args, progress=progress.append, cancel=lambda: progress[-1] >= 0.899)
        except ExportCancelled:
            pass
        else:
            raise AssertionError("Late cancellation ignored")
        assert first.read_bytes() == b"previous" and len(list(output.iterdir())) == 1
        export_wiggle(*args)
        assert len(list(output.iterdir())) == options.frame_count
        with Image.open(first) as frame:
            assert frame.size == (17, 9)
        assert not list(root.glob(".wiggle-backup-*"))


def _run_checks(output_dir):
    _check_png_replacement()
    import splattricia.gui as gui
    layouts = _check_gui(output_dir)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        from .cache import build_cache_identity, cache_paths, write_cache_record, is_valid_cache
        src = work/'source.png'
        Image.new('RGB',(16,12),'#987654').save(src)
        checkpoint = {'name':'test','size':128}
        identity = build_cache_identity(src, checkpoint, 1080, 35.)
        ply, record = cache_paths(work, 'image', identity)
        assert not is_valid_cache(ply,record,identity)
        ply.write_bytes(b'ply\nformat ascii 1.0\nelement vertex 0\nend_header\n')
        write_cache_record(record,ply,src,identity)
        assert is_valid_cache(ply,record,identity)
        for params in [(checkpoint,2160,35.),(checkpoint,1080,50.),({'name':'other'},1080,35.)]:
            assert not is_valid_cache(ply,record,build_cache_identity(src,*params))
        Image.new('RGB',(16,12),'#56789a').save(src)
        assert not is_valid_cache(ply,record,build_cache_identity(src,checkpoint,1080,35.))
        ply.write_bytes(ply.read_bytes().replace(b'vertex 0', b'vertex 1'))
        assert not is_valid_cache(ply,record,identity)
        ply.write_bytes(b'')
        assert not is_valid_cache(ply,record,identity)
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
                gray_anaglyph=True)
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
            from .photo_profiles import Photos
            calls.clear()
            for old in root.glob('*.jpg'):
                old.unlink()
            result = module.render_ply_to_outputs(ply_path=root/'test.ply', sbs_path=root/'sbs.png',
                anaglyph_path=None, cross_path=root/'cross.tif', device=torch.device('cpu'),
                photos=Photos(sbs='png16', cross='tif16', enabled=False),
                deviation_permille=20, window_position_percent=100, window_back_permille=0,
                float_left_permille=10, float_right_permille=0, float_top_permille=0, float_bottom_permille=0,
                gray_anaglyph=False)
            assert result.anaglyph_seconds == 0 and not list(root.glob('anaglyph.*'))
            assert (root/'sbs.png').read_bytes()[24:26] == bytes([16, 2])
            with Image.open(root/'cross.tif') as image:
                assert image.tag_v2[258] == (16, 16, 16)
                assert image.getpixel((16, 8))[1] > image.getpixel((80, 8))[1]
    finally:
        module.load_ply, module.GSplatRenderer, torch.cuda.synchronize, module.save_sbs_jpeg = originals
