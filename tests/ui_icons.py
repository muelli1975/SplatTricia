"""Compare the actual small and large Windows icons with the project's ICO."""
import ctypes as C
from ctypes import wintypes as W
from functools import lru_cache
import hashlib
from pathlib import Path


class IconInfo(C.Structure):
    _fields_ = [('icon', W.BOOL), ('x', W.DWORD), ('y', W.DWORD),
                ('mask', W.HBITMAP), ('color', W.HBITMAP)]


def _images(hwnd):
    user = C.WinDLL("user32")
    gdi = C.WinDLL("gdi32")
    user.SendMessageTimeoutW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM,
                                         W.UINT, W.UINT, C.POINTER(C.c_size_t)]
    user.GetClassLongPtrW.argtypes = [W.HWND, C.c_int]
    user.GetClassLongPtrW.restype = C.c_size_t
    user.GetIconInfo.argtypes = [W.HANDLE, C.POINTER(IconInfo)]
    gdi.GetBitmapBits.argtypes = [W.HBITMAP, W.LONG, C.c_void_p]
    gdi.DeleteObject.argtypes = [W.HANDLE]
    result = []
    for size, index in ((0, -34), (1, -14)):
        native = C.c_size_t()
        if not user.SendMessageTimeoutW(hwnd, 0x7f, size, 0, 2, 1500, C.byref(native)):
            raise AssertionError(('WM_GETICON timeout', hwnd, size))
        handle = native.value or user.GetClassLongPtrW(hwnd, index)
        info = IconInfo()
        if not handle or not user.GetIconInfo(handle, C.byref(info)):
            raise AssertionError(('missing icon', hwnd, size))
        try:
            count = gdi.GetBitmapBits(info.color, 0, None)
            assert count > 0
            bits = C.create_string_buffer(count)
            assert gdi.GetBitmapBits(info.color, count, bits) == count
            result.append(hashlib.sha256(bits.raw).hexdigest())
        finally:
            gdi.DeleteObject(info.color)
            gdi.DeleteObject(info.mask)
    return result


@lru_cache(maxsize=32)
def _expected(app, dpi):
    import tkinter as tk
    path = Path(__file__).resolve().parents[1] / 'assets' / (app.lower() + '.ico')
    assert path.is_file(), path
    ref = tk.Tk()
    ref.withdraw()
    try:
        ref.iconbitmap(str(path))
        ref.update_idletasks()
        return _images(int(str(ref.tk.call('wm', 'frame', '.')), 0))
    finally:
        ref.destroy()


def check_icon(hwnd, app, dpi, role):
    actual = _images(hwnd)
    expected = _expected(app, dpi)
    assert actual == expected, ('wrong window icon', app, dpi, role, actual, expected)
    print('ICON OK', app, dpi, role, *(h[:12] for h in actual), flush=True)
