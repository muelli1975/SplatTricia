"""Limit a scaled Windows main window to its current monitor, in physical pixels."""


def fit_rect(work, frame, origin, size, scale):
    left, top, right, bottom = work
    border, caption = frame
    w = min(size[0], max(1, int((right - left - border) / scale)))
    h = min(size[1], max(1, int((bottom - top - caption) / scale)))
    width = round(w * scale) + border
    height = round(h * scale) + caption
    x = max(left, min(origin[0], right - width))
    y = max(top, min(origin[1], bottom - height))
    return (x, y, width, height), (w, h)


def fit_after_scale(window, scale, minimum):
    """Run once after CTk's scaling callback. Never move a zoomed or iconic window."""
    import ctypes as ct
    from ctypes import wintypes as wt

    if window.state() != "normal" or window._get_window_scaling() != scale:
        return

    class MonitorInfo(ct.Structure):
        _fields_ = [("cbSize", wt.DWORD), ("monitor", wt.RECT),
                    ("work", wt.RECT), ("flags", wt.DWORD)]

    user = ct.WinDLL("user32")
    user.GetAncestor.restype = wt.HWND
    user.MonitorFromWindow.restype = wt.HANDLE
    hwnd = wt.HWND(user.GetAncestor(wt.HWND(window.winfo_id()), 2))  # GA_ROOT
    if not hwnd.value or user.IsZoomed(hwnd) or user.IsIconic(hwnd):
        return
    monitor = wt.HANDLE(user.MonitorFromWindow(hwnd, 2))  # nearest monitor
    info = MonitorInfo(ct.sizeof(MonitorInfo))
    outer, client = wt.RECT(), wt.RECT()
    if not (user.GetMonitorInfoW(monitor, ct.byref(info))
            and user.GetWindowRect(hwnd, ct.byref(outer))
            and user.GetClientRect(hwnd, ct.byref(client))):
        return
    frame = (outer.right - outer.left - client.right,
             outer.bottom - outer.top - client.bottom)
    work = (info.work.left, info.work.top, info.work.right, info.work.bottom)
    size = (round(client.right / scale), round(client.bottom / scale))
    origin = outer.left, outer.top
    # The OS may have resized the native window before CTk ran its callback.
    # Prefer the last normal geometry observed at the preceding stable DPI.
    previous = getattr(window, "_fit_before_scale", None)
    if previous:
        if previous[0] == monitor.value:
            origin = previous[3]
        size = previous[4]
    rect, fitted = fit_rect(work, frame, origin, size, scale)
    _, available = fit_rect(work, frame, origin, minimum, scale)
    window.minsize(*available)
    # CTk temporarily fixes the maximum as well as the minimum during a change.
    window._set_scaled_min_max()
    current = (outer.left, outer.top, outer.right - outer.left, outer.bottom - outer.top)
    if rect != current:
        # SWP_NOZORDER | SWP_NOACTIVATE. Signed offsets support left-hand monitors.
        if not user.SetWindowPos(hwnd, None, *rect, 0x0004 | 0x0010):
            return
    window._fit_before_scale = (monitor.value, rect[:2], fitted, origin, size)


def remember_geometry(window, monitor, origin, size):
    # A fractional DPI round trip can cost a pixel. Keep the requested
    # geometry if this event is just the result of our own fitting.
    last = getattr(window, "_fit_before_scale", None)
    if (last and last[0] == monitor
            and all(abs(a - b) <= 1 for a, b in zip(last[1] + last[2], origin + size))):
        return
    window._fit_before_scale = (monitor, origin, size, origin, size)


def track_normal_window(window):
    """Observe only real changes to the main window, without a polling timer."""
    import ctypes as ct
    from ctypes import wintypes as wt

    user = ct.WinDLL("user32")
    user.GetAncestor.restype = wt.HWND
    user.MonitorFromWindow.restype = wt.HANDLE

    def capture(event):
        if event.widget is not window or getattr(window, "_fit_pending", False):
            return
        hwnd = wt.HWND(user.GetAncestor(wt.HWND(window.winfo_id()), 2))
        if not hwnd.value or window.state() != "normal":
            return
        scale = window._get_window_scaling()
        if user.GetDpiForWindow(hwnd) != round(scale * 96):
            return
        outer, client = wt.RECT(), wt.RECT()
        if user.GetWindowRect(hwnd, ct.byref(outer)) and user.GetClientRect(hwnd, ct.byref(client)):
            remember_geometry(window, user.MonitorFromWindow(hwnd, 2), (outer.left, outer.top),
                              (round(client.right / scale), round(client.bottom / scale)))

    window.bind("<Configure>", capture, add="+")


def schedule_fit(window, scale, minimum):
    window._fit_pending = True

    def apply():
        if scale != window._get_window_scaling():
            return
        try:
            fit_after_scale(window, scale, minimum)
        finally:
            window._fit_pending = False

    window.after_idle(apply)
