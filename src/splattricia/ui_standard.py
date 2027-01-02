"""Shared Tk controls for Gestaltungs- und Bedienstandard 0.18 (offline copy)."""
import tkinter as tk
from tkinter import font, ttk

STANDARD = "0.18"
MENU_EDGE = "#555555"
MENU_HOVER = "#282828"
BASE, EDGE, TEXT, MUTED = "#181818", "#333333", "#f2f2f2", "#727272"
GOLD, LIGHT, RED = "#9c7c38", "#c6a95e", "#7f3939"

# Verbindliche Layoutabstände in logischen Pixeln. Bei geteilten Rändern
# zählen beide Seiten zusammen. CTk bzw. der jeweilige DPI-Helfer skaliert.
GAP_LABEL = 4     # Beschriftung über dem Feld, eng verbundene Elemente
GAP_CONTROL = 8   # Nachbaraktionen und Zeilen derselben Gruppe
INSET = 12        # Bereichsrand, Titel neben Beschreibung
GAP_SECTION = 16  # getrennte Funktionsgruppen
HALF_CONTROL = GAP_CONTROL // 2
HALF_SECTION = GAP_SECTION // 2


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


def indicator(widget, size, selected=False, disabled=False, hover=False, focus=False,
              *, diameter=0, gap=0):
    """One cached glyph per state and DPI, shared by Tk and CTk controls."""
    from PIL import Image, ImageDraw, ImageTk
    root = widget._root()
    cache = vars(root).setdefault("_indicator_images", {})
    hover = hover and not disabled
    focus = focus and not (disabled or hover)
    key = size, selected, disabled, hover, focus, diameter, gap
    if key in cache:
        return cache[key]
    scale = 4
    side = size * scale
    unit = side / 24
    ink = "#444444" if disabled else GOLD
    edge = EDGE if disabled else LIGHT if hover else GOLD if selected else "#757575"
    img = Image.new("RGBA", (side, side))
    draw = ImageDraw.Draw(img)
    width = round(2 * unit)
    if diameter:
        pad = round((24 - diameter) * unit / 2)
        draw.ellipse((pad, pad, side-pad-1, side-pad-1), fill="#202020", outline=edge, width=width)
        if selected:
            pad += round(5 * unit)
            draw.ellipse((pad, pad, side-pad-1, side-pad-1), fill=MUTED if disabled else GOLD)
    else:
        draw.rounded_rectangle((0, 0, side-1, side-1), radius=width,
                               fill=ink if selected else "#202020", outline=edge, width=width)
        if selected:
            draw.line([(round(x*unit), round(y*unit)) for x, y in ((5.5, 12.5), (10.5, 17), (18.5, 6.5))],
                      fill="#b8b8b8" if disabled else TEXT, width=round(2.6*unit), joint="curve")
    if focus:
        for i in range(width, side-width, round(5*unit)):
            end = min(i+round(3*unit)-1, side-width-1)
            for offset in (0, side-round(unit)):
                draw.rectangle((offset, i, offset+round(unit)-1, end), LIGHT)
                draw.rectangle((i, offset, end, offset+round(unit)-1), LIGHT)
    img = img.resize((size, size), Image.Resampling.BOX)
    if gap:
        img = img.crop((0, 0, size+gap, size))
    cache[key] = ImageTk.PhotoImage(img, master=root)
    return cache[key]


def keyboard_focus(widget):
    return getattr(widget._root(), "_keyboard_navigation", False)


def _refresh_cue(widget):
    if isinstance(widget, ttk.Widget):
        widget.state(["!user1" if keyboard_focus(widget) else "user1"])
    elif isinstance(widget, tk.Misc):
        refresh = getattr(widget, "_refresh_indicator", None)
        if refresh is not None:
            refresh()


def _install_navigation(root):
    """Observe input before a widget or class binding can consume it."""
    if hasattr(root, "_keyboard_navigation"):
        return
    root._keyboard_navigation = False
    tag = "DesktopNavigation"

    def mapped(event):
        w = event.widget
        if not isinstance(w, tk.Misc):
            return
        tags = w.bindtags()
        if tag not in tags:
            w.bindtags((tag,) + tags)
        if isinstance(w, ttk.Widget):
            _refresh_cue(w)

    def switch(keyboard):
        if root._keyboard_navigation == keyboard:
            return
        root._keyboard_navigation = keyboard
        try:
            target = root.focus_get()
        except KeyError:  # Tcl-owned popup
            return
        _refresh_cue(target)

    root.bind_all("<Map>", mapped, add="+")
    for key in ("Tab", "ISO_Left_Tab"):
        root.bind_class(tag, "<KeyPress-%s>" % key, lambda e: switch(True))
    for button in (1, 2, 3):
        root.bind_class(tag, "<ButtonPress-%d>" % button, lambda e: switch(False))
    root.bind_class(tag, "<FocusIn>", lambda e: _refresh_cue(e.widget))


def paint_indicator(box, *, radio=False):
    """The canvas supplies the hit target. The cached glyph supplies the pixels."""
    canvas = box._canvas
    size = round(box._apply_widget_scaling(24 if radio else box._checkbox_width))
    disabled = box._state == "disabled"
    focused = box._focused and keyboard_focus(box) and not (disabled or box._over)
    glyph = indicator(box, size, box._check_state, disabled, box._over,
                      diameter=22 if radio else 0)
    for tag in ("inner_parts", "border_parts", "checkmark"):
        canvas.itemconfigure(tag, state="hidden")
    if canvas.find_withtag("indicator"):
        canvas.itemconfigure("indicator", image=glyph)
    else:
        canvas.create_image(0, 0, image=glyph, anchor="nw", tags="indicator")
    canvas.delete("key_edge")
    if focused:
        r = round(box._apply_widget_scaling(2))
        end = size - 1
        canvas.create_line(r, 0, end-r, 0, end, r, end, end-r, end-r, end, r, end,
                           0, end-r, 0, r, r, 0, fill=LIGHT, width=max(1, round(size/24)),
                           dash=(3, 2), tags=("key_edge", "radio_focus" if radio else "check_focus"))


def _checkbox_style(root, style, name):
    element = "Standard04.check"
    if element not in style.element_names():
        size = max(24, round(18 * float(root.tk.call("tk", "scaling"))))
        def box(selected=False, disabled=False, hover=False, focus=False):
            return indicator(root, size, selected, disabled, hover, focus, gap=5)
        style.element_create(element, "image", box(),
                             ("disabled", "selected", box(True, disabled=True)),
                             ("disabled", box(disabled=True)),
                             ("active", "selected", box(True, hover=True)),
                             ("active", box(hover=True)),
                             ("focus", "!user1", "selected", box(True, focus=True)),
                             ("focus", "!user1", box(focus=True)), ("selected", box(True)))
    style.layout(name, [("Checkbutton.padding", {"sticky": "nswe", "children": [
        (element, {"side": "left", "sticky": "w"}),
        ("Checkbutton.label", {"side": "left", "sticky": "nswe"})]})])


def menu_options(master, *, headings=False):
    """Native Tk menu palette. Only X11 needs room for a Tk-drawn outline."""
    system = master.tk.call("tk", "windowingsystem")
    options = dict(tearoff=False, background=BASE, foreground=TEXT,
                   activebackground=MENU_HOVER, activeforeground=TEXT,
                   disabledforeground=LIGHT if headings else MUTED, selectcolor=LIGHT)
    if system != "aqua":
        options.update(borderwidth=int(system == "x11"), activeborderwidth=0, relief="flat")
    return options


def mark_choices(menu, values, current):
    """One reserved icon column. Keep free text and action labels unchanged."""
    size = font.Font(root=menu, font=menu.tk.call(menu._w, "cget", "-font")).metrics("linespace")
    if getattr(menu, "_choice_size", None) != size:
        menu._choice_icons = [tick(menu, active, size) for active in (False, True)]
        menu._choice_size = size
    for index, value in enumerate(values):
        menu.entryconfigure(index, image=menu._choice_icons[value == current], compound="left")


def _menu_edge(root, event):
    """X11 draws Tk menus as windows. Keep the existing menu and its bindings."""
    call = root.tk.call
    menu = str(event.widget)
    if not call("winfo", "exists", menu) or str(call(menu, "cget", "-type")) != "normal":
        return
    if call("winfo", "exists", menu + ".edge_top"):
        return
    # Tk Menu has no outline colour. Place the four edges inside its flat
    # border, out of the entries. Their lifetime is that of the menu.
    call(menu, "configure", "-borderwidth", 1, "-relief", "flat")
    for side, anchor, x, y, extent in (
            ("top", "nw", 0, 0, ("-relwidth", 1, "-height", 1)),
            ("bottom", "sw", 0, 1, ("-relwidth", 1, "-height", 1)),
            ("left", "nw", 0, 0, ("-width", 1, "-relheight", 1)),
            ("right", "ne", 1, 0, ("-width", 1, "-relheight", 1))):
        edge = menu + ".edge_" + side
        call("frame", edge, "-background", MENU_EDGE, "-borderwidth", 0,
             "-highlightthickness", 0, "-takefocus", 0)
        call("place", edge, "-bordermode", "outside", "-anchor", anchor,
             "-relx", x, "-rely", y, *extent)


def _mark_list(root, event):
    """Decorate only the Tk listbox. The combobox still commits by index."""
    lb = str(event.widget)
    call = root.tk.call
    if not lb.endswith(".popdown.f.l"):
        return
    box = lb.removesuffix(".popdown.f.l")
    values = root.tk.splitlist(call(box, "cget", "-values"))
    # Some Tk versions return an empty Tcl string before the first selection.
    current = call(box, "current")
    index = -1 if current == "" else int(current)
    variable = call(lb, "cget", "-listvariable")
    if not variable or not values:
        return
    # Tk rebuilds this display list at every posting, including after Escape.
    root.setvar(variable, tuple(("✓  " if i == index else "    ") + v
                                for i, v in enumerate(values)))
    # Native list navigation moves the dotted active row independently of the tick.
    call(lb, "configure", "-activestyle", "dotbox", "-background", BASE, "-foreground", TEXT,
         "-selectbackground", MENU_HOVER,
         "-selectforeground", TEXT, "-exportselection", 0)
    if 0 <= index < len(values):
        call(lb, "itemconfigure", index, "-foreground", LIGHT, "-selectforeground", LIGHT,
             "-selectbackground", MENU_HOVER)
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
    need = max(f.measure(v) for v in values) + f.measure("✓  ") + f.metrics("linespace") + logical_px(box, 12)
    extra = max(0, min(need, box.winfo_screenwidth()) - box.winfo_width())
    original = box.cget("style") or "TCombobox"
    if not extra and not original.startswith("Fit04"):
        return
    if not original.startswith("Fit04"):
        original = "Fit04%d.%s" % (box.winfo_id(), original)
        box.configure(style=original)
    x = box.winfo_rootx()
    left, _, right, _ = hint_area(box, x + box.winfo_width() // 2, box.winfo_rooty())
    extra = max(0, min(extra, right - left - box.winfo_width()))
    shift = max(0, x + box.winfo_width() + extra - right)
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


def _blur(event):
    event.widget._ui_held = None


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


def field_edge(canvas, focused, *, dashed=False):
    """One physical pixel for editable and fixed choices, even at 150% DPI."""
    canvas.delete("field_edge")
    canvas.create_rectangle(0, 0, canvas.winfo_width()-1, canvas.winfo_height()-1,
                            width=1, outline=LIGHT if focused else EDGE,
                            dash=(3, 2) if focused and dashed else (), tags="field_edge")


def track_dropdown(menu):
    """CTk 5.2.2 leaves destroyed menus registered for later DPI changes."""
    from customtkinter import ScalingTracker

    def forget(event):
        ScalingTracker.remove_widget(menu._set_scaling, menu)

    tk.Misc.bind(menu, "<Destroy>", forget, add="+")


def prepare_dropdown(menu, values=None, current=None):
    """CTk resets platform defaults on DPI and appearance changes."""
    menu.configure(**menu_options(menu))
    if values is not None:
        mark_choices(menu, values, current)


class InputEdge:
    """One physical pixel on all sides, independent of Tk scaling and focus."""
    def __init__(self, *args, **kwargs):
        kwargs.update(border_width=1, corner_radius=0)
        super().__init__(*args, **kwargs)
        tk.Misc.bind(self._canvas, "<Configure>", self._frame, add="+")
        self._entry.bind("<FocusIn>", self._focus_input, add="+")
        self._entry.bind("<FocusOut>", self._frame, add="+")

    def reveal_input(self):
        """Scrollable forms override this to bring the field into view."""

    def _focus_input(self, event):
        if self._state != "disabled":
            self.reveal_input()
        self._frame()

    def configure(self, **kwargs):
        super().configure(**kwargs)
        if "state" in kwargs:
            self._frame()

    def _draw(self, *args, **kwargs):
        super()._draw(*args, **kwargs)
        self._frame()

    def _frame(self, event=None):
        canvas = self._canvas
        enabled = self._state != "disabled"
        focused = enabled and str(self.tk.call("focus")) == str(self._entry)
        # CTk rounds its own border up at 150%. Blend it into the input area
        # and draw one edge around the whole field, including the arrow.
        fill = self._apply_appearance_mode(self._fg_color)
        if fill == "transparent":
            fill = self._apply_appearance_mode(self._bg_color)
        canvas.itemconfig("border_parts_left" if self._canvas.find_withtag("inner_parts_left")
                          else "border_parts", fill=fill, outline=fill)
        canvas.itemconfig("dropdown_arrow", fill=LIGHT if enabled else MUTED)
        field_edge(canvas, focused)


def control_colors(style, *, numbers=False):
    """Only paint existing elements. Keep native dimensions and arrow layouts."""
    # Tk gives the drop-down list and scrollbar a shared one-pixel grid
    # margin. Paint that margin once instead of framing each child.
    style.layout("ComboboxPopdownFrame", [("Frame.border", {"sticky": "nswe"})])
    style.configure("ComboboxPopdownFrame", background=MENU_EDGE, borderwidth=0, relief="flat")
    thumb = [("disabled", "#282828"), ("pressed", "#808080"),
             ("active", "#737373"), ("!disabled", "#555555")]
    arrow = [("disabled", MUTED), ("!disabled", LIGHT)]
    for name in ("TScrollbar", "Vertical.TScrollbar", "Horizontal.TScrollbar",
                 "Dialog.Vertical.TScrollbar"):
        style.configure(name, background="#555555", troughcolor=BASE, arrowcolor=LIGHT)
        style.map(name, background=thumb, lightcolor=thumb, darkcolor=thumb,
                  arrowcolor=arrow)
    for name in ("TCombobox", "TMenubutton"):
        style.map(name, arrowcolor=arrow)
        # Match the single closed-field edge. Preserve native arrow bindings.
        style.map(name, lightcolor=[("!disabled", "#202020"), ("disabled", "#202020")],
                  darkcolor=[("!disabled", "#202020"), ("disabled", "#202020")])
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
        for cls in ("CTkEntry", "CTkComboBox", "CTkOptionMenu"):
            if cls in ctk_theme:
                ctk_theme[cls]["corner_radius"] = 0
        ctk_theme["CTkScrollbar"].update(button_color="#555555", button_hover_color="#737373")
        control_colors(ttk.Style(root))
    _install_navigation(root)
    root._ui_images = []
    root._ui_roles = {**dict.fromkeys(starts, "start"), **dict.fromkeys(stops, "danger")}
    for cls in ("TButton", "TCheckbutton", "TMenubutton"):
        root.bind_class(cls, "<Map>", _ready, add="+")
    root.option_add("*TCombobox*Listbox.borderWidth", 0)
    root.option_add("*TCombobox*Listbox.highlightThickness", 0)
    # Windows and Aqua own the outer edge of native menus.
    if root.tk.call("tk", "windowingsystem") == "x11":
        root.option_add("*Menu.borderWidth", 1)
        root.option_add("*Menu.relief", "flat")
        root.bind_class("Menu", "<Map>", lambda e: _menu_edge(root, e), add="+")
    root.bind_class("ComboboxListbox", "<Map>", lambda e: _mark_list(root, e), add="+")
    for seq in ("<Map>", "<Configure>"):
        root.bind_class("TCombobox", seq, _fit_popup, add="+")
    for seq in ("<ButtonPress-1>", "<Down>"):
        root.bind_class("Standard04Combo", seq, _fit_popup)
    for key in ("space", "Return", "KP_Enter"):
        root.bind_class("Standard04Keys", "<KeyPress-%s>" % key, _press)
        root.bind_class("Standard04Keys", "<KeyRelease-%s>" % key, _release)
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


def visible_frame(frame, area):
    """Return the nearest fitting rectangle in monitor coordinates."""
    x, y, right, bottom = frame
    left, top, end, lower = area
    w, h = min(right - x, end - left), min(bottom - y, lower - top)
    if w <= 0 or h <= 0:
        return frame
    x = min(max(x, left), end - w)
    y = min(max(y, top), lower - h)
    return x, y, x + w, y + h


def fit_initial_position(window):
    """Run once while the mapped main window is still transparent."""
    import sys
    if sys.platform != "win32":
        return
    import ctypes as c
    from ctypes import wintypes as wt

    class Monitor(c.Structure):
        _fields_ = [('size', wt.DWORD), ('monitor', wt.RECT),
                    ('work', wt.RECT), ('flags', wt.DWORD)]

    def coords(rect):
        return rect.left, rect.top, rect.right, rect.bottom

    window.update_idletasks()
    user = c.WinDLL("user32")
    user.GetAncestor.restype = wt.HWND
    user.MonitorFromWindow.restype = wt.HANDLE
    handle = wt.HWND(user.GetAncestor(wt.HWND(window.winfo_id()), 2))
    if not handle or user.IsIconic(handle) or user.IsZoomed(handle):
        return
    monitor = wt.HANDLE(user.MonitorFromWindow(handle, 2))
    info = Monitor(c.sizeof(Monitor))
    outer = wt.RECT()
    if not (user.GetMonitorInfoW(monitor, c.byref(info)) and
            user.GetWindowRect(handle, c.byref(outer))):
        return
    # DWM excludes invisible resize margins. SetWindowPos includes them.
    visible = wt.RECT()
    if c.WinDLL('dwmapi').DwmGetWindowAttribute(handle, 9, c.byref(visible), c.sizeof(visible)):
        visible = outer
    frame = coords(visible)
    result = visible_frame(frame, coords(info.work))
    if result == frame:
        return
    dx, dy, dr, db = (a - b for a, b in zip(result, frame))
    flags = 0x0014  # SWP_NOZORDER | SWP_NOACTIVATE
    if dx == dr and dy == db:
        flags |= 0x0001  # SWP_NOSIZE
    if user.SetWindowPos(handle, None, outer.left + dx, outer.top + dy,
                         outer.right - outer.left + dr - dx,
                         outer.bottom - outer.top + db - dy, flags):
        window.update_idletasks()


def fit_bounds(work, size, scale, frame):
    """Fit the client size without overriding the window manager’s placement."""
    l, t, r, b = work
    fw, fh = frame
    width = max(1, min(size[0], int((r - l - fw - 8) / scale)))
    height = max(1, min(size[1], int((b - t - fh - 8) / scale)))
    return width, height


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
    """Choose a usable initial size. The window manager chooses the position."""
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
    w, h = fit_bounds(bounds, (width, height), scale, (fw, fh))
    window.minsize(min(w, minimum[0]), min(h, minimum[1]))
    window.geometry(f"{w}x{h}")
    return w, h


def logical_px(widget, value):
    """Tk scaling is pixels per point. CTk's own dimensions stay logical."""
    return round(value * float(widget.tk.call("tk", "scaling")) * .75)


def hint_area(widget, x, y):
    """Return work area in root coordinates, including negative origins."""
    system = widget.tk.call("tk", "windowingsystem")
    if system == "win32":
        import ctypes as ct
        from ctypes import wintypes as wt

        class Info(ct.Structure):
            _fields_ = [("size", wt.DWORD), ("rect", wt.RECT),
                        ("work", wt.RECT), ("flags", wt.DWORD)]

        user = ct.windll.user32
        nearest = user.MonitorFromPoint
        nearest.argtypes = (wt.POINT, wt.DWORD)
        nearest.restype = wt.HANDLE
        handle = nearest(wt.POINT(x, y), 2)
        info = Info(ct.sizeof(Info))
        if handle and user.GetMonitorInfoW(wt.HANDLE(handle), ct.byref(info)):
            r = info.work
            return r.left, r.top, r.right, r.bottom
    left, top = widget.winfo_vrootx(), widget.winfo_vrooty()
    right, bottom = left + widget.winfo_vrootwidth(), top + widget.winfo_vrootheight()
    return left, top, right, bottom


def dialog_origin(area_at, center, size, saved=None, frame=(12, 40)):
    """Keep absolute positions on any available monitor, including negative origins."""
    w, h = size
    fw, fh = frame
    if saved is not None:
        x, y = saved
        left, top, right, bottom = area_at(x + w // 2, y + h // 2)
        if left <= x <= right - w - fw and top <= y <= bottom - h - fh:
            return saved
    cx, cy = center
    left, top, right, bottom = area_at(cx, cy)
    return (max(left, min(cx - w // 2, right - w - fw)),
            max(top, min(cy - h // 2, bottom - h - fh)))


def place_dialog(window, kind, size=None):
    """Call before showing an owned window. Keep positions only on this Tk root."""
    owner = window.master.winfo_toplevel()
    if not owner.winfo_viewable():
        return
    root = window._root()
    if not hasattr(root, '_dialog_positions'):
        root._dialog_positions = {}
    positions = root._dialog_positions
    saved = positions.get(kind)
    window.update_idletasks()
    if not hasattr(window, '_position_binding'):
        import sys

        def record():
            if window.winfo_exists() and window.winfo_ismapped() and window.wm_state() == 'normal':
                positions[kind] = (window.winfo_x(), window.winfo_y())

        def remember(event):
            if event.widget is not window:
                return
            record()
            # On Aqua the native frame can finish moving after Configure.
            # Schedule on the root so closing the dialog cannot strand a Tcl command.
            if sys.platform == 'darwin':
                root.after_idle(record)

        window._position_binding = tk.Misc.bind(window, '<Configure>', remember, add='+')
    if size is None:
        size = (window.winfo_width(), window.winfo_height())
        if min(size) <= 1:
            size = (window.winfo_reqwidth(), window.winfo_reqheight())
    center = (owner.winfo_rootx() + owner.winfo_width() // 2,
              owner.winfo_rooty() + owner.winfo_height() // 2)
    frame = (logical_px(window, 16), logical_px(window, 40))
    x, y = dialog_origin(lambda x, y: hint_area(window, x, y), center, size,
                         saved, frame)
    # Tk interprets "-N" as distance from the far edge. "+-N" is absolute.
    # Bypass CTk's size conversion for these desktop coordinates.
    tk.Wm.wm_geometry(window, f'+{x}+{y}')


class DialogPlacement:
    """Replace simpledialog's proposed position just before its first display."""
    def wm_deiconify(self):
        if self.parent is not None:
            place_dialog(self, (type(self).__name__, self.title()))
        return super().wm_deiconify()


def hint_origin(bounds, field, size, gap):
    left, top, right, bottom = bounds
    x, y, width, height = field
    w, h = size
    below, above = y + height + gap, y - gap - h
    if below + h > bottom and (above >= top or y - top > bottom - y - height):
        below = above
    return max(left, min(x, right - w)), max(top, min(below, bottom - h))


def hint_label(window, text, limit=None):
    """Use one label so the frame is outside the text padding."""
    px = lambda n: max(1, logical_px(window, n))
    label = tk.Label(window, text=text, foreground=TEXT, background="#303030",
                     font=(font.nametofont("TkDefaultFont", root=window).actual("family"), -px(12)), justify="left", borderwidth=0,
                     padx=px(10), pady=px(7), highlightthickness=1,
                     highlightbackground="#858585", highlightcolor="#858585",
                     wraplength=min(px(340), limit) if limit else px(340))
    label.pack()
    return label


def _dismiss_hint(root):
    current = getattr(root, "_displayed_hint", None)
    if current is not None:
        current.hide()
        return "break"


def watch_hint(owner):
    """Place Escape before widget shortcuts, even when focus is elsewhere."""
    root = owner.control._root()
    _dismiss_hint(root)
    root._displayed_hint = owner
    if not hasattr(root, "_hint_tag"):
        root._hint_tag = "DismissControlHint"
        root.bind_class(root._hint_tag, "<Escape>", lambda event: _dismiss_hint(root))
        def lose_focus(event):
            _dismiss_hint(root)
        root.bind_class(root._hint_tag, "<FocusOut>", lose_focus)
    path = str(root.tk.call("focus"))
    owner.focus_path = path
    if path:
        tags = root.tk.splitlist(root.tk.call("bindtags", path))
        if root._hint_tag not in tags:
            root.tk.call("bindtags", path, (root._hint_tag,) + tags)


def forget_hint(owner):
    root = owner.control._root()
    if getattr(root, "_displayed_hint", None) is owner:
        root._displayed_hint = None
        path = owner.focus_path
        if path and root.tk.call("winfo", "exists", path):
            tags = root.tk.splitlist(root.tk.call("bindtags", path))
            root.tk.call("bindtags", path, tuple(t for t in tags if t != root._hint_tag))


class ControlHint:
    """One timer per target. Crossing the six-pixel gap does not close the hint."""
    def __init__(self, widget, text, enabled=lambda: True):
        self.control, self.text, self.enabled = widget, text, enabled
        self.window = self.timer = self.bridge = None
        # CTk delegates pointer bindings to canvas and label. Key or focus
        # bindings there would make both decorations separate Tab targets.
        widget.bind("<Enter>", self.schedule, add="+")
        widget.bind("<ButtonPress>", self.hide, add="+")
        widget.bind("<Leave>", self.leave, add="+")
        tk.Misc.bind(widget, "<FocusIn>", self.schedule, add="+")
        for seq in ("<FocusOut>", "<Escape>", "<Unmap>", "<Destroy>"):
            tk.Misc.bind(widget, seq, self.hide, add="+")

    def stay(self, event=None):
        if self.bridge is not None:
            self.control.after_cancel(self.bridge)
            self.bridge = None

    def leave(self, event=None):
        if self.window is None:
            self.hide()
        else:
            self.stay()
            self.bridge = self.control.after(160, self.hide)

    def schedule(self, event=None):
        self.stay()
        if self.window is None and self.timer is None and self.enabled():
            self.timer = self.control.after(500, self.show)

    def hide(self, event=None):
        self.stay()
        if self.timer is not None:
            self.control.after_cancel(self.timer)
            self.timer = None
        if self.window is not None:
            forget_hint(self)
            window, self.window = self.window, None
            window.destroy()
            if event is not None and event.keysym == "Escape":
                return "break"

    def show(self):
        self.timer = None
        widget = self.control
        if not widget.winfo_viewable() or not self.enabled() or self.window is not None:
            return
        text = self.text() if callable(self.text) else self.text
        if not text:
            return
        x, y = widget.winfo_rootx(), widget.winfo_rooty()
        w, h = widget.winfo_width(), widget.winfo_height()
        bounds = hint_area(widget, x + w // 2, y + h // 2)
        win = self.window = tk.Toplevel(widget, takefocus=False)
        win.withdraw()
        win.overrideredirect(True)
        if widget.tk.call("tk", "windowingsystem") == "win32":
            win.attributes("-toolwindow", True)
        hint_label(win, text, max(1, bounds[2] - bounds[0] - logical_px(widget, 24)))
        win.bind("<Enter>", self.stay)
        win.bind("<Leave>", self.leave)
        win.update_idletasks()
        if self.window is not win:
            return
        size = win.winfo_reqwidth(), win.winfo_reqheight()
        left, top = hint_origin(bounds, (x, y, w, h), size, logical_px(widget, 6))
        win.geometry(f"+{left}+{top}")
        watch_hint(self)
        win.deiconify()
