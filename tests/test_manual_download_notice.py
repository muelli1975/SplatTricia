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

if __name__ == '__main__':
    root = tk.Tk()
    root.update()
    for lang in ('de', 'en'):
        for approve in (True, False):
            def drive(dialog, window):
                dialog.update()
                assert_dark_caption(dialog)
                actions = dialog.initial_focus.master.children
                assert actions['accept'].cget('text') == ('Modellseite öffnen' if lang == 'de' else 'Open model page')
                actions['accept' if approve else 'cancel'].invoke()
            with patch.object(app_dialogs.ManualDownloadNotice, 'wait_window', drive):
                result = app_dialogs.ask_model_download('SHARP', 'Modell · 2,8 GB',
                    parent=root, language=lang, action=('Modellseite öffnen','Open model page'))
                assert result == approve
    root.destroy()
