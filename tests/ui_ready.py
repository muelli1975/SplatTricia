"""Passive Win32 checks before any simulated input or focus adjustment."""
import ctypes as c
from ctypes import wintypes as W
from time import monotonic

user = c.windll.user32


class ThreadInfo(c.Structure):
    _fields_ = [('size', W.DWORD), ('flags', W.DWORD)] + [
        (field, W.HWND) for field in ('active', 'focus', 'capture', 'menu', 'move', 'caret')
    ] + [('bounds', W.RECT)]


def _focus_snapshot(hwnd):
    state = ThreadInfo()
    state.size = c.sizeof(state)
    thread = user.GetWindowThreadProcessId(hwnd, None)
    if not thread or not user.GetGUIThreadInfo(thread, c.byref(state)):
        raise c.WinError()
    fg = user.GetForegroundWindow()
    focused = state.focus == hwnd or bool(state.focus and user.IsChild(hwnd, state.focus))
    return fg == hwnd, state.active == hwnd, focused


def sample(hwnd, start):
    foreground, active, focused = _focus_snapshot(hwnd)
    t = monotonic()
    reply = c.c_size_t()
    ok = user.SendMessageTimeoutW(hwnd, 0, 0, 0, 0x0002, 500, c.byref(reply))
    end = monotonic()
    # A slow reply can span an activation change. Do not count an
    # initially focused window that has dropped behind another by then.
    front_now, active_now, focused_now = _focus_snapshot(hwnd)
    return dict(at=round(t-start, 3), foreground=foreground and front_now,
                active=active and active_now, focus=focused and focused_now,
                before_reply=[foreground, active, focused],
                after_reply=[front_now, active_now, focused_now],
                enabled=bool(user.IsWindowEnabled(hwnd)) and not user.IsIconic(hwnd),
                responded=bool(ok), delay=round(end-t, 3), ready=round(end-start, 3))
