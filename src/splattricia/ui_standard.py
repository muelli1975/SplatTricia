"""Shared Tk controls for Gestaltungs- und Bedienstandard 0.8 (offline copy)."""
import tkinter as tk
from tkinter import font, ttk

STANDARD = "0.8"
BASE, EDGE, TEXT, MUTED = "#181818", "#333333", "#f2f2f2", "#727272"
GOLD, LIGHT, RED = "#9c7c38", "#c6a95e", "#7f3939"


def colors(role, disabled=False, hover=False, focus=False):
    """Fill, stroke, foreground, width and dash. Geometry is state independent."""
    if disabled:
        return BASE, EDGE, MUTED, 1, False
    if hover:
        if role == "danger":
            return "#944545", "#944545", TEXT, 2, False
        if role == "start":
            return LIGHT, LIGHT, "#111111", 2, False
        return "#282828", GOLD, TEXT, 2, False
    ink = LIGHT if role == "start" else TEXT
    if focus:
        return BASE, "#e58a8a" if role == "danger" else LIGHT, ink, 1, True
    border = {"danger": RED, "start": GOLD}.get(role, EDGE)
    return BASE, border, ink, 1 if border == EDGE else 2, False


def tick(master, active, size):
    img = tk.PhotoImage(master=master, width=size, height=size)
    if active:
        draw_tick(img, size, LIGHT)
    return img


def draw_tick(img, size, ink):
    for x in range(size // 5, size * 5 // 6):
        y = int(size * .64 - abs(x - size * .4))
        img.put(ink, to=(x, y, x + 1, y + max(2, size // 9)))


def _tile(master, spec):
    # Two fixed pixels of padding, with tiled edges. Never draw two focus rings.
    fill, line, _, width, dashed = spec
    img = tk.PhotoImage(master=master, width=14, height=14)
    img.put(fill, to=(0, 0, 14, 14))
    for i in range(14):
        if not dashed or i % 5 < 3:
            for x in (0, 14 - width):
                img.put(line, to=(x, i, x + width, i + 1))
                img.put(line, to=(i, x, i + 1, x + width))
    return img


def _button_style(root, style, name, menu):
    role = getattr(root, "_ui_roles", {}).get(name, "normal")
    element = "Standard04." + role
    if element not in style.element_names():
        normal, off, hot, ring = [_tile(root, spec) for spec in
                                 (colors(role), colors(role, disabled=True),
                                  colors(role, hover=True), colors(role, focus=True))]
        root._ui_images.extend((normal, off, hot, ring))
        style.element_create(element, "image", normal, ("disabled", off),
                             ("active", hot), ("pressed", hot), ("selected", hot),
                             ("focus", "!user1", ring), border=2, sticky="nswe")
    if style.layout(name)[0][0] == element:
        return
    children = [("Button.label", {"sticky": "nswe"})]
    if menu:
        children.insert(0, ("Menubutton.indicator", {"side": "right", "sticky": "e"}))
    padding = ("Button.padding", {"sticky": "nswe", "children": children})
    style.layout(name, [(element, {"sticky": "nswe", "children": [padding]})])
    hot = colors(role, hover=True)[2]
    style.configure(name, background=BASE, foreground=colors(role)[2], arrowcolor=LIGHT)
    style.map(name, foreground=[("disabled", MUTED), ("active", hot), ("selected", hot),
                                ("pressed", hot), ("!disabled", colors(role)[2])],
              background=[("disabled", BASE), ("active", colors(role, hover=True)[0]),
                          ("!disabled", BASE)], arrowcolor=[("disabled", MUTED), ("!disabled", LIGHT)])


def _checkbox_style(root, style, name):
    element = "Standard04.check"
    if element not in style.element_names():
        size = max(24, round(18 * float(root.tk.call("tk", "scaling"))))
        def box(selected=False, disabled=False, hover=False, focus=False):
            img = tk.PhotoImage(master=root, width=size + 5, height=size)
            line = EDGE if disabled else LIGHT if focus else TEXT if hover else "#757575"
            fill = "#444444" if disabled else GOLD if selected else "#202020"
            img.put(line, to=(0, 0, size, size))
            img.put(fill, to=(1, 1, size-1, size-1))
            if selected:
                draw_tick(img, size, TEXT)
            root._ui_images.append(img)
            return img
        style.element_create(element, "image", box(),
                             ("disabled", "selected", box(True, disabled=True)),
                             ("disabled", box(disabled=True)),
                             ("active", "selected", box(True, hover=True)),
                             ("active", box(hover=True)),
                             ("focus", "selected", box(True, focus=True)),
                             ("focus", box(focus=True)), ("selected", box(True)))
    style.layout(name, [("Checkbutton.padding", {"sticky": "nswe", "children": [
        (element, {"side": "left", "sticky": "w"}),
        ("Checkbutton.label", {"side": "left", "sticky": "nswe"})]})])


def _mark_list(root, event):
    """Decorate only the Tk listbox. The combobox still commits by index."""
    lb = str(event.widget)
    call = root.tk.call
    if not lb.endswith(".popdown.f.l"):
        return
    box = lb.removesuffix(".popdown.f.l")
    values = root.tk.splitlist(call(box, "cget", "-values"))
    index = int(call(box, "current"))
    variable = call(lb, "cget", "-listvariable")
    if not variable or not values:
        return
    # Tk rebuilds this display list at every posting, including after Escape.
    root.setvar(variable, tuple(("✓  " if i == index else "    ") + v
                                for i, v in enumerate(values)))
    if 0 <= index < len(values):
        call(lb, "itemconfigure", index, "-foreground", LIGHT, "-selectforeground", LIGHT,
             "-selectbackground", "#282828")
        call(lb, "selection", "set", index)
        call(lb, "activate", index)
        call(lb, "see", index)


def _fit_popup(event):
    box = event.widget
    if not isinstance(box, ttk.Combobox):
        return
    if "Standard04Combo" not in box.bindtags():
        box.bindtags((box.bindtags()[0], "Standard04Combo") + box.bindtags()[1:])
    values = box.cget("values")
    if not values:
        return
    f = font.Font(root=box, font=box.cget("font"))
    need = max(f.measure(v) for v in values) + 2 * f.metrics("linespace") + 8
    extra = max(0, min(need, box.winfo_screenwidth()) - box.winfo_width())
    original = box.cget("style") or "TCombobox"
    if not extra and not original.startswith("Fit04"):
        return
    if not original.startswith("Fit04"):
        original = "Fit04%d.%s" % (box.winfo_id(), original)
        box.configure(style=original)
    shift = max(0, box.winfo_rootx() + box.winfo_width() + extra - box.winfo_screenwidth())
    ttk.Style(box).configure(original, postoffset=(-min(extra, shift), 0, extra, 0))


def _ready(event):
    widget = event.widget
    if not isinstance(widget, (ttk.Button, ttk.Checkbutton, ttk.Menubutton)):
        return
    name = widget.cget("style") or widget.winfo_class()
    root = widget._root()
    style = ttk.Style(root)
    if isinstance(widget, ttk.Menubutton):
        if name.startswith("Prompt."):
            _button_style(root, style, name, True)
        return
    if isinstance(widget, ttk.Checkbutton):
        _checkbox_style(root, style, name)
    else:
        _button_style(root, style, name, False)
    keys(widget)


def keys(widget):
    if "Standard04Keys" not in widget.bindtags():
        widget.bindtags(("Standard04Keys",) + widget.bindtags())


def _press(event):
    w = event.widget
    if event.keysym != "space" and isinstance(w, ttk.Checkbutton):
        return "break"
    if isinstance(w, ttk.Widget):
        w.state(["!user1"])
    if getattr(w, "_ui_release", None):
        w.after_cancel(w._ui_release)
        w._ui_release = None
    if not getattr(w, "_ui_held", None):
        w._ui_held = event.keysym
        w.invoke()
    return "break"


def _release(event):
    # X11 can emit an artificial release/press pair during auto-repeat.
    w = event.widget
    def clear():
        w._ui_held = w._ui_release = None
    w._ui_release = w.after_idle(clear)
    return "break"


def _mouse(event):
    if isinstance(event.widget, ttk.Widget):
        event.widget.state(["user1"])


def _blur(event):
    event.widget._ui_held = None
    if isinstance(event.widget, ttk.Widget):
        event.widget.state(["!user1"])


def heading_font(root, *, subtitle=False):
    """Tk negative sizes are physical pixels. Convert from 96 dpi once."""
    family = font.nametofont("TkDefaultFont", root=root).actual("family")
    size = 14 if subtitle else 26
    pixels = round(size * round(root.winfo_fpixels("1i")) / 96)
    return family, -pixels, "normal" if subtitle else "bold"


def control_fonts(root, *, compact=False, ctk_theme=None):
    """Set inherited control fonts before measuring the first layout."""
    family = ("Segoe UI" if root.tk.call("tk", "windowingsystem") == "win32"
              else font.nametofont("TkDefaultFont", root=root).actual("family"))
    if ctk_theme is not None:
        # CTk already scales logical pixels. Explicit title, status and symbol fonts win.
        ctk_theme["CTkFont"].update(family=family, size=13, weight="normal")
    else:
        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            font.nametofont(name, root=root).configure(
                family=family, size=9 if compact else 10, weight="normal")


def control_colors(style, *, numbers=False):
    """Only paint existing elements. Keep native dimensions and arrow layouts."""
    thumb = [("disabled", "#282828"), ("pressed", "#808080"),
             ("active", "#737373"), ("!disabled", "#555555")]
    for name in ("TScrollbar", "Vertical.TScrollbar", "Horizontal.TScrollbar",
                 "Dialog.Vertical.TScrollbar"):
        style.configure(name, background="#555555", troughcolor=BASE, arrowcolor="#b8b8b8")
        style.map(name, background=thumb, lightcolor=thumb, darkcolor=thumb,
                  arrowcolor=[("disabled", MUTED), ("!disabled", "#b8b8b8")])
    arrow = [("disabled", MUTED), ("!disabled", LIGHT)]
    for name in ("TCombobox", "TMenubutton"):
        style.map(name, arrowcolor=arrow)
    if numbers:
        style.map("TSpinbox", arrowcolor=arrow,
                  background=[("disabled", "#202020"), ("active", "#404040"),
                              ("!disabled", "#282828")])
        _number_wheel(style.master)


def _number_wheel(root):
    """Route one wheel event either to the spinbox or to its scrolling parent."""
    def wheel(event):
        box = event.widget
        if box.instate(["disabled"]) or str(box.tk.call("focus")) != str(box):
            return
        delta = 1 if event.num == 4 else -1 if event.num == 5 else event.delta
        if delta:
            # Use Tk's own stepping, range limits and validation even at a bound.
            box.event_generate("<<Increment>>" if delta > 0 else "<<Decrement>>")
        return "break"

    # Replace only the ttk spinbox wheel binding. Returning normally skips
    # native stepping but leaves the toplevel's scroll handler in the chain.
    system = root.tk.call("tk", "windowingsystem")
    root.bind_class("TSpinbox", "<MouseWheel>", wheel)
    if system == "x11":
        for sequence in ("<Button-4>", "<Button-5>"):
            root.bind_class("TSpinbox", sequence, wheel)
    elif system == "aqua":
        root.bind_class("TSpinbox", "<Option-MouseWheel>", wheel)


def install(root, *, starts=(), stops=(), compact=False, ctk_theme=None):
    """Register once per Tk interpreter, leaving other application shortcuts alone."""
    control_fonts(root, compact=compact, ctk_theme=ctk_theme)
    if ctk_theme is not None:
        ctk_theme["CTkScrollbar"].update(button_color="#555555", button_hover_color="#737373")
        control_colors(ttk.Style(root))
    root._ui_images = []
    root._ui_roles = {**dict.fromkeys(starts, "start"), **dict.fromkeys(stops, "danger")}
    for cls in ("TButton", "TCheckbutton", "TMenubutton"):
        root.bind_class(cls, "<Map>", _ready, add="+")
    root.bind_class("ComboboxListbox", "<Map>", lambda e: _mark_list(root, e), add="+")
    for seq in ("<Map>", "<Configure>"):
        root.bind_class("TCombobox", seq, _fit_popup, add="+")
    for seq in ("<ButtonPress-1>", "<Down>"):
        root.bind_class("Standard04Combo", seq, _fit_popup)
    for key in ("space", "Return", "KP_Enter"):
        root.bind_class("Standard04Keys", "<KeyPress-%s>" % key, _press)
        root.bind_class("Standard04Keys", "<KeyRelease-%s>" % key, _release)
    root.bind_class("Standard04Keys", "<ButtonPress-1>", _mouse)
    root.bind_class("Standard04Keys", "<FocusOut>", _blur)


def action(widget, role):
    """Keep the original font and padding when an action changes in place."""
    style = widget.cget("style") or "TButton"
    if style.startswith(("Start04.", "Danger04.")):
        style = style.split(".", 1)[1]
    name = ("Start04." if role == "start" else "Danger04.") + style
    if widget.cget("style") == name:
        return
    root = widget._root()
    root._ui_roles[name] = role
    _button_style(root, ttk.Style(root), name, False)
    widget.configure(style=name)


def fit_bounds(work, size, scale, frame):
    """Client size in toolkit units and outer origin in desktop coordinates."""
    l, t, r, b = work
    fw, fh = frame
    width = max(1, min(size[0], int((r - l - fw - 8) / scale)))
    height = max(1, min(size[1], int((b - t - fh - 8) / scale)))
    x = l + max(0, (r - l - fw - round(width * scale)) // 2)
    y = t + max(0, (b - t - fh - round(height * scale)) // 2)
    return width, height, x, y


def work_area(window):
    """Read the Windows work area in the same DPI context as the Tk window."""
    if window.tk.call("tk", "windowingsystem") == "win32":
        import ctypes
        from ctypes.wintypes import RECT
        area = RECT()
        if ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(area), 0):
            return area.left, area.top, area.right, area.bottom
    return 0, 0, window.winfo_screenwidth(), window.winfo_screenheight()


def fit_window(window, width, height, minimum, *, scale=1, menu=False):
    """Set a definite position before revealing the window, avoiding OS cascading."""
    import ctypes
    if window.tk.call("tk", "windowingsystem") != "win32":
        return
    user = ctypes.windll.user32
    # Native frame and caption follow the calling application's DPI awareness.
    edge = user.GetSystemMetrics(92)
    fw = 2 * (user.GetSystemMetrics(32) + edge)
    fh = 2 * (user.GetSystemMetrics(33) + edge) + user.GetSystemMetrics(4)
    if menu:
        fh += user.GetSystemMetrics(15)
    bounds = work_area(window)
    w, h, x, y = fit_bounds(bounds, (width, height), scale, (fw, fh))
    window.minsize(min(w, minimum[0]), min(h, minimum[1]))
    window.geometry(f"{w}x{h}+{x}+{y}")
    return w, h
