"""Observe the first visible frame and the layout of a packaged Windows application."""
import ctypes
from ctypes import wintypes as W
import json
from pathlib import Path
import subprocess
import sys
import time

import psutil
from PIL import ImageGrab

user = ctypes.windll.user32 if sys.platform == "win32" else None
CALLBACK = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM) if user else None


def rectangle(hwnd):
    box = W.RECT()
    user.GetWindowRect(hwnd, ctypes.byref(box))
    return box.left, box.top, box.right - box.left, box.bottom - box.top


def opaque(hwnd):
    alpha = ctypes.c_ubyte()
    flags = W.DWORD()
    if user.GetLayeredWindowAttributes(hwnd, None, ctypes.byref(alpha), ctypes.byref(flags)):
        return not (flags.value & 2 and alpha.value == 0)
    return True


def observe(executable, output):
    output.mkdir(parents=True, exist_ok=True)
    user.SetProcessDPIAware()
    process = subprocess.Popen([str(executable)], cwd=executable.parent)
    owner = psutil.Process(process.pid)
    pids = {process.pid}
    window = None
    samples = []
    screenshots = []
    start = time.monotonic()
    first = None
    last_refresh = 0

    @CALLBACK
    def top(hwnd, unused):
        nonlocal window
        pid = W.DWORD()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value not in pids or not user.IsWindowVisible(hwnd) or not opaque(hwnd):
            return True
        title = ctypes.create_unicode_buffer(256)
        klass = ctypes.create_unicode_buffer(64)
        user.GetWindowTextW(hwnd, title, len(title))
        user.GetClassNameW(hwnd, klass, len(klass))
        caption = title.value.casefold()
        if klass.value == "TkTopLevel" and (executable.stem.casefold() in caption or caption in ("", "tk", "ctk")):
            window = hwnd
            return False
        return True

    try:
        while time.monotonic() - start < 90:
            now = time.monotonic()
            if window is None:
                if now - last_refresh > .10:
                    try:
                        pids.update(child.pid for child in owner.children(recursive=True))
                    except psutil.NoSuchProcess:
                        if not any(psutil.pid_exists(pid) for pid in pids):
                            break
                    last_refresh = now
                user.EnumWindows(top, 0)
            if window is not None and user.IsWindowVisible(window) and opaque(window):
                if first is None:
                    first = now
                elapsed = round(1000 * (now - first))
                x, y, width, height = rectangle(window)
                widgets = {}
                @CALLBACK
                def child(hwnd, unused):
                    if user.IsWindowVisible(hwnd):
                        left, upper, w, h = rectangle(hwnd)
                        if w >= 30 and 10 <= h <= 90 and x <= left < x+width and y <= upper < y+height:
                            widgets[int(hwnd)] = left-x, upper-y, w, h
                    return True
                user.EnumChildWindows(window, child, 0)
                samples.append((elapsed, (x, y, width, height), widgets))
                if len(screenshots) < 4 and elapsed >= (0, 100, 350, 1500)[len(screenshots)]:
                    screenshots.append(ImageGrab.grab())
                if elapsed >= 2000:
                    break
            time.sleep(.005)
    finally:
        subprocess.run(["taskkill", "/pid", str(process.pid), "/t", "/f"], capture_output=True)
    if not samples or samples[-1][0] < 2000:
        raise RuntimeError("The main window did not stay visible for two seconds")
    stable_window, stable_widgets = samples[-1][1:]
    moved = set()
    for elapsed, bounds, widgets in samples:
        for hwnd in widgets.keys() & stable_widgets.keys():
            if max(abs(a-b) for a,b in zip(widgets[hwnd],stable_widgets[hwnd])) > 4:
                moved.add(hwnd)
    report = {"initial": samples[0][1], "final": stable_window, "moved_controls": len(moved),
              "initial_controls": len(samples[0][2]), "final_controls": len(stable_widgets)}
    (output/"geometry.json").write_text(json.dumps(report, indent=2))
    for index, image in enumerate(screenshots):
        image.save(output/f"frame-{index}.png")
    print("STARTUP", json.dumps(report), flush=True)
    if any(max(abs(a-b) for a,b in zip(bounds, stable_window)) > 2 for _,bounds,_ in samples):
        raise AssertionError("The visible main window moved or changed size")
    if len(moved) >= 3 or len(samples[0][2]) < len(stable_widgets) * .75:
        raise AssertionError("The visible controls were still being laid out")


def check_package(pattern, program, output):
    import glob
    import tempfile
    import zipfile
    matches = glob.glob(pattern)
    if len(matches) != 1:
        raise RuntimeError(f"Expected one built package matching {pattern!r}, found {matches}")
    target = Path(matches[0]).resolve()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        if target.suffix.lower() == ".zip":
            with zipfile.ZipFile(target) as archive:
                archive.extractall(temp)
            executable, = Path(temp).rglob(program + ".exe")
        else:
            executable = target
        for attempt in range(2):
            observe(executable, Path(output) / str(attempt))


if __name__ == "__main__":
    check_package(*sys.argv[1:])
