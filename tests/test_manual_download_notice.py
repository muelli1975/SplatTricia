import sys
import tkinter as tk
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from splattricia import app_dialogs

def assert_dark_caption(window):
    """Sample the visible native caption after Windows finishes painting it."""
    import ctypes
    from ctypes import wintypes
    import time
    window.lift()
    window.update()
    user = ctypes.WinDLL('user32')
    hwnd = wintypes.HWND(int(window.tk.call('wm', 'frame', window._w), 0))
    user.SetForegroundWindow(hwnd)
    for _ in range(12):
        window.update()
        time.sleep(.04)
    rect = wintypes.RECT()
    assert user.GetWindowRect(hwnd, ctypes.byref(rect))
    y = (rect.top + window.winfo_rooty()) // 2
    user.GetDC.restype = wintypes.HDC
    dc = user.GetDC(None)
    assert dc
    try:
        gdi = ctypes.WinDLL('gdi32')
        gdi.GetPixel.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
        gdi.GetPixel.restype = wintypes.DWORD
        colors = [gdi.GetPixel(dc, rect.left + (rect.right-rect.left)*pct//100, y)
                  for pct in range(45, 70)]
        assert all(rgb != 0xffffffff for rgb in colors)
        assert sum(max(rgb & 255, (rgb >> 8) & 255, (rgb >> 16) & 255) <= 64
                   for rgb in colors) > len(colors)//2, colors
    finally:
        user.ReleaseDC(None, wintypes.HDC(dc))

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


if __name__ == '__main__':
    root = tk.Tk()
    icon = Path(__file__).resolve().parents[1] / "assets/splattricia.ico"
    root.app_dir = icon.parent.parent
    root.iconbitmap(default=str(icon))
    root.update()
    for lang in ('de', 'en'):
        for approve in (True, False):
            def drive(dialog, window):
                dialog.update()
                check_opening(dialog, icon)
                assert_dark_caption(dialog)
                actions = dialog.initial_focus.master.children
                assert actions['accept'].cget('text') == ('Modellseite öffnen' if lang == 'de' else 'Open model page')
                actions['accept' if approve else 'cancel'].invoke()
            with patch.object(app_dialogs.ManualDownloadNotice, 'wait_window', drive):
                result = app_dialogs.ask_model_download('SHARP', 'Modell · 2,8 GB',
                    parent=root, language=lang, action=('Modellseite öffnen','Open model page'))
                assert result == approve
    root.destroy()
