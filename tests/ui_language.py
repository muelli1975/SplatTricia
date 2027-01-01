"""Verify a real language switch and restart on the regular Windows package."""
import ctypes as c
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import subprocess
from time import monotonic, sleep

from PIL import ImageGrab
from ui_evidence import digest
from ui_ready import sample
from ui_review import box
from ui_windows import APP, VERSION, archive, exe, monitor, out, press, scale, sha, u, windows


def wait_for(check, label, timeout=5):
    end = monotonic() + timeout
    while monotonic() < end:
        if result := check():
            return result
        sleep(.04)
    raise AssertionError(label)


def popup(pid):
    hwnd = 0
    while hwnd := u.FindWindowExW(None, hwnd, '#32768', None):
        owner = W.DWORD()
        u.GetWindowThreadProcessId(hwnd, c.byref(owner))
        if owner.value == pid and u.IsWindowVisible(hwnd):
            return box(hwnd)


def active(hwnd):
    return u.GetForegroundWindow() == hwnd and u.IsWindowVisible(hwnd)


def switch(dpi, lang, target, settings):
    name = f'language-{dpi}-{lang}'
    caption = {'de': 'Sprache geändert', 'en': 'Language changed'}[lang]
    u.SetCursorPos(4, 4)
    start = monotonic()
    proc = subprocess.Popen([str(exe)], cwd=exe.parent)
    try:
        main, title, _ = wait_for(lambda: windows(proc.pid), 'missing main window', 25)[-1]
        ready = sample(main, start)
        assert APP in title and monitor(main) == u.GetDpiForWindow(main) == dpi
        assert all(ready[k] for k in ('foreground', 'active', 'focus', 'enabled', 'responded')), ready
        bounds = box(main)
        sleep(.8)
        assert active(main) and box(main) == bounds
        ImageGrab.grab(bbox=tuple(bounds)).save(out / (name + '-initial.png'))
        assert press(main, 9) and press(main, 40)  # Tab, Down
        rect = wait_for(lambda: popup(proc.pid), 'language list did not open')
        work = W.RECT()
        assert u.SystemParametersInfoW(48, 0, c.byref(work), 0)
        assert work.left <= rect[0] < rect[2] <= work.right
        assert work.top <= rect[1] < rect[3] <= work.bottom
        sleep(.2)
        ImageGrab.grab(bbox=tuple(rect)).save(out / (name + '-menu.png'))
        assert popup(proc.pid) == rect and active(main)
        # Windows does not reliably move the native popup selection on
        # Home/End. Hit the chosen item in the actual two-row menu.
        left, top, right, bottom = rect
        item = 1 if target == 'en' else 0
        assert u.SetCursorPos((left + right) // 2, top + (2 * item + 1) * (bottom - top) // 4)
        sleep(.25)
        assert popup(proc.pid) == rect and active(main)
        ImageGrab.grab(bbox=tuple(rect)).save(out / (name + '-selection.png'))
        u.mouse_event(2, 0, 0, 0, 0)
        try:
            sleep(.08)
        finally:
            u.mouse_event(4, 0, 0, 0, 0)
        u.SetCursorPos(4, 4)
        def dialog():
            return next((hw for hw, text, _ in windows(proc.pid)
                         if hw != main and text == caption and active(hw)), None)
        dlg = wait_for(dialog, 'missing localized restart notice: ' + caption)
        sleep(.3)
        assert dialog() == dlg and not popup(proc.pid)
        ImageGrab.grab(bbox=tuple(box(dlg))).save(out / (name + '-dialog.png'))
        assert press(dlg, 13)
        wait_for(lambda: active(main) and not u.IsWindowVisible(dlg), 'focus not returned')
        assert box(main) == bounds
        assert json.loads(settings.read_text(encoding='utf-8'))['language'] == target
    except Exception:
        print('LANGUAGE FAILURE', name, windows(proc.pid), popup(proc.pid),
              json.loads(settings.read_text(encoding='utf-8')).get('language'), flush=True)
        ImageGrab.grab().save(out / (name + '-failure.png'))
        raise
    finally:
        for hw, _, _ in windows(proc.pid):
            u.PostMessageW(hw, 16, 0, 0)
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
    assert proc.returncode == 0
    assert json.loads(settings.read_text(encoding='utf-8'))['language'] == target
    print('LANGUAGE OK', dpi, lang, caption, target, flush=True)
    return dict(dpi=dpi, language=lang, next_language=target, caption=caption,
                frame=bounds, menu=rect, ready=ready, exit=proc.returncode)


if __name__ == '__main__':
    if not __debug__ or os.getenv('UI04_TEST_EXE') or os.getenv('GH_TOKEN'):
        raise RuntimeError('Requires isolated desktop and normal executable')
    build = json.loads(archive.with_name('build.json').read_text(encoding='utf-8-sig'))
    assert build['app'] == APP == 'SplatTricia' and build['version'] == VERSION
    assert build['mode'] == 'regular' and sha == build['exe_sha256']
    assert exe == Path('ui-unpacked', APP, APP + '.exe').resolve()
    assert digest(archive) == build['archive_sha256']
    settings = exe.parent / 'settings.json'
    original = settings.read_bytes() if settings.exists() else None
    rows = []
    try:
        settings.write_text('{"language":"de"}', encoding='utf-8')
        for dpi in (96, 120, 144):
            scale(dpi)
            # Never rewrite settings between the two processes.
            rows.append(switch(dpi, 'de', 'en', settings))
            rows.append(switch(dpi, 'en', 'de', settings))
            assert rows[-1]['frame'] == rows[-2]['frame']
    finally:
        if original is None:
            settings.unlink(missing_ok=True)
        else:
            settings.write_bytes(original)
        scale(96)
    assert digest(exe) == sha
    (out / 'language.json').write_text(json.dumps(dict(build=build, checks=rows),
                                       ensure_ascii=False, indent=2), encoding='utf-8')
