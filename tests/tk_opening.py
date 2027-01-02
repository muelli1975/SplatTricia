"""Observe Tk map geometry and compare the first rendered client with later frames."""
from contextlib import contextmanager
import os
import time
from unittest.mock import patch
from PIL import ImageGrab
try:
    from .ui_opening import evaluate, capture_client
except ImportError:
    from ui_opening import evaluate, capture_client


def bounds(win):
    # Raw Tk dimensions, independent of CustomTkinter logical scaling.
    x, y, w, h = (int(win.tk.call('winfo', key, str(win)))
                  for key in ('rootx', 'rooty', 'width', 'height'))
    return (x, y, x+w, y+h)


@contextmanager
def observe_tk(root, typ, *, static=False, layout=None):
    """Start before construction. Record the opaque transition for staged windows."""
    geometry, layouts, samples = [], [], []
    target = []
    # Xvfb and Xorg without a compositor report alpha=1 even immediately
    # after alpha=0. Track the application release point independently.
    staged = set()

    def observe(win):
        if not isinstance(win, typ) or not win.winfo_viewable():
            return
        if win in staged or float(win.attributes('-alpha')) <= 0:
            return
        if not target:
            target.append(win)
        if win is target[0]:
            geometry.append(bounds(win))
            if layout:
                layouts.append(layout(win))
    def mapped(event):
        observe(event.widget)
    orig = typ.attributes
    def attributes(win, *args, **kwargs):
        result = orig(win, *args, **kwargs)
        if len(args) == 2 and args[0] == '-alpha':
            if float(args[1]) <= 0:
                staged.add(win)
            else:
                staged.discard(win)
                observe(win)
        return result
    key = root.bind_class('all', '<Map>', mapped, add='+')
    try:
        with patch.object(typ, 'attributes', attributes):
            yield
            root.update()
            if not target:
                raise AssertionError('no visible map or opacity transition')
            win = target[0]
            options = {}
            platform = win.tk.call('tk', 'windowingsystem')
            if platform == 'x11':
                options['xdisplay'] = os.environ['DISPLAY']
            start = time.monotonic()
            while True:
                stamp = time.monotonic()-start
                if not win.winfo_viewable():
                    raise AssertionError('window disappeared')
                observe(win)
                rect = bounds(win)
                if platform == 'win32':
                    hwnd = int(str(win.tk.call('wm', 'frame', win)), 0)
                    rect, frame = capture_client(hwnd, None, typ.__name__)
                else:
                    frame = ImageGrab.grab(rect, **options).convert('RGB')
                samples.append((stamp, rect, frame))
                if stamp >= .65:
                    break
                time.sleep(.012)
                root.update()
            if geometry.count(geometry[-1]) != len(geometry):
                raise AssertionError(('opening geometry', geometry[0], geometry[-1]))
            if layouts and layouts.count(layouts[-1]) != len(layouts):
                raise AssertionError(('opening controls', layouts[0], layouts[-1]))
            evaluate(samples, tag=typ.__name__, static=static)
    finally:
        root._unbind(('bind', 'all', '<Map>'), key)
