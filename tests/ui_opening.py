"""Client-area regression checks. Capture on discovery, before focus or readiness waits."""
import time


def require_series(rows):
    """Fail closed on missing, incomplete or rejected evidence, also during replay."""
    if not isinstance(rows, list) or len(rows) < 3:
        raise ValueError('missing opening frames')
    start, area, _ = rows[0]
    x, y, right, bottom = area
    if right <= x or bottom <= y:
        raise ValueError('empty opening area')
    previous = start
    for stamp, rect, change in rows:
        if stamp < previous or rect != area or change is not None:
            raise ValueError(f'unstable opening at {stamp}s: {rect}, {change}')
        previous = stamp
    if previous - start < .6 or not any(0 < t-start <= .3 for t, _, _ in rows):
        raise ValueError('insufficient early or settled observations')


def evaluate(samples, folder=None, tag='window', *, static=False):
    """Compare every observation, including transient changes that revert by the end."""
    from PIL import ImageChops
    if not samples:
        raise ValueError('no visible frames')
    final = samples[-1][2]
    rows = []
    for stamp, area, image in samples:
        x, y, right, bottom = area
        if image.size != (right-x, bottom-y) or image.size != final.size:
            change = 'resized'
        elif image.getbbox() is None or image.getcolors(1) is not None:
            change = 'blank'
        else:
            change = ImageChops.difference(image, final).getbbox()
            if change and not static:
                # A blinking insertion point is allowed in editable windows.
                l, t, r, b = change
                if r-l <= 3 and b-t <= 40:
                    change = None
        rows.append([round(stamp, 4), area, change])
    try:
        require_series(rows)
    except ValueError as exc:
        if folder is not None:
            bad = next((i for i, (_, rect, diff) in enumerate(rows)
                        if diff or rect != rows[-1][1]), 0)
            for label, index in [('first', 0), ('changed', bad), ('final', -1)]:
                samples[index][2].save(folder / f'{tag}-{label}.png')
        raise ValueError(f'{tag}: {exc}') from exc
    return rows


def check_caption(strip):
    """Check the background, ignoring title text, buttons and activation accents."""
    from PIL import ImageStat
    median = ImageStat.Stat(strip.convert('L')).median[0]
    if median < 8 or median > 95:
        raise ValueError(f'black or bright title bar, median luminance {median}')


def capture_client(hwnd, folder, tag):
    import ctypes as c
    from ctypes import wintypes as W
    from PIL import ImageGrab
    user = c.windll.user32
    handle = W.HWND(hwnd)
    rect, p = W.RECT(), W.POINT()
    alpha, flags = c.c_ubyte(), W.DWORD()
    layered = user.GetLayeredWindowAttributes(handle, None, c.byref(alpha), c.byref(flags))
    if not user.IsWindowVisible(handle) or (layered and flags.value & 2 and not alpha.value):
        raise ValueError('window disappeared during observation')
    if not user.GetClientRect(handle, c.byref(rect)) or not user.ClientToScreen(handle, c.byref(p)):
        raise c.WinError()
    if min(rect.right, rect.bottom) <= 0:
        raise ValueError('empty client area')
    area = (p.x, p.y, p.x+rect.right, p.y+rect.bottom)
    # One desktop read for both the title and the client. A titleless
    # window must not sample pixels from the desktop above its client.
    outer = W.RECT()
    if c.windll.dwmapi.DwmGetWindowAttribute(handle, 9, c.byref(outer), c.sizeof(outer)):
        if not user.GetWindowRect(handle, c.byref(outer)):
            raise c.WinError()
    height = max(0, p.y - outer.top)
    # IsWindowVisible reflects WS_VISIBLE before the first desktop composition.
    # Synchronize to the compositor, without a timer or discarding any sample.
    if c.windll.dwmapi.DwmFlush():
        raise ValueError('desktop composition unavailable')
    frame = ImageGrab.grab(bbox=(p.x, p.y-height, area[2], area[3]),
                           include_layered_windows=True).convert('RGB')
    if height >= 12:
        try:
            check_caption(frame.crop((0, height//4, rect.right, height*3//4)))
        except ValueError:
            if folder is not None:
                frame.save(folder / f'{tag}-caption.png')
            raise
    return area, frame.crop((0, height, rect.right, frame.height))


def watch(hwnd, folder, tag, *, static=False):
    start = time.monotonic()
    samples = []
    while True:
        elapsed = time.monotonic() - start
        samples.append((elapsed, *capture_client(hwnd, folder, tag)))
        if elapsed >= .65:
            break
        time.sleep(.012)
    rows = evaluate(samples, folder, tag, static=static)
    samples[0][2].save(folder / f'{tag}-first.png')
    return rows


def open_help(user, main, windows, pid, titles):
    if user.GetForegroundWindow() != main:
        raise ValueError('lost focus before F1')
    sent = time.monotonic()
    user.keybd_event(112, 0, 0, 0)
    user.keybd_event(112, 0, 2, 0)
    while time.monotonic() - sent < 4:
        for hwnd, title, _ in windows(pid):
            if hwnd != main:
                if title not in titles:
                    raise ValueError(f'unexpected first dialog: {title}')
                return hwnd, title, round(time.monotonic()-sent, 3)
        time.sleep(.005)
    raise ValueError('F1 did not open')
