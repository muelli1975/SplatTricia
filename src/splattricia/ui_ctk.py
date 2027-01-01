"""CustomTkinter controls for desktop standard 0.11."""
import tkinter as tk
from tkinter import font
import customtkinter as ctk

from . import ui_standard as ui


def reveal(widget):
    """Expose the current keyboard target in a scrollable frame."""
    parent = widget.master
    while parent is not None:
        if isinstance(parent, tk.Canvas) and parent.bbox("all"):
            top = widget.winfo_rooty() - parent.winfo_rooty()
            bottom = top + widget.winfo_height() - parent.winfo_height()
            extent = parent.bbox("all")[3] - parent.bbox("all")[1]
            if extent and (top < 0 or bottom > 0):
                parent.yview_moveto(parent.yview()[0] + (top if top < 0 else bottom) / extent)
            break
        parent = parent.master


class _Control:
    _over = _focused = False

    def _navigation(self):
        take = self.register(lambda path: int(self.winfo_viewable() and self._state != "disabled"))
        self.tk.call(self._w, "configure", "-takefocus", take)
        tk.Misc.bind(self, "<FocusIn>", self._focus, add="+")
        tk.Misc.bind(self, "<FocusOut>", self._focus, add="+")
        tk.Misc.bind(self._canvas, "<Configure>", lambda e: self._paint(), add="+")
        ui.keys(self)

    def _focus(self, event):
        self._focused = event.type == tk.EventType.FocusIn
        self._paint()
        if self._focused:
            reveal(self)

    def _outline(self, line, width=1, dash=False):
        canvas = self._canvas
        canvas.delete("standard04")
        if line:
            n = max(1, round(self._apply_widget_scaling(width)))
            x = n // 2
            y = n - x
            canvas.create_rectangle(x, x, canvas.winfo_width()-y, canvas.winfo_height()-y,
                                    outline=line, width=n, dash=(3, 2) if dash else (),
                                    tags="standard04")

    def _draw(self, *args, **kwargs):
        super()._draw(*args, **kwargs)
        self._paint()

    def _on_enter(self, event=None):
        self._over = True
        self._paint()

    def _on_leave(self, event=None):
        self._over = False
        self._paint()


class CTkButton(_Control, ctk.CTkButton):
    def __init__(self, *args, role="normal", **kwargs):
        self.role = role
        kwargs.update(corner_radius=0, border_width=2)
        super().__init__(*args, **kwargs)
        self._navigation()

    def configure(self, **kwargs):
        self.role = kwargs.pop("role", self.role)
        if "corner_radius" in kwargs:
            kwargs["corner_radius"] = 0
        if "border_width" in kwargs:
            kwargs["border_width"] = 2
        super().configure(**kwargs)
        self._paint()

    def _clicked(self, event=None):
        self.invoke()

    def _paint(self):
        fill, line, ink, width, dash = ui.colors(
            self.role, self._state == "disabled", self._over, self._focused)
        for tag in ("inner_parts", "border_parts"):
            self._canvas.itemconfig(tag, fill=fill, outline=fill)
        for label in (self._text_label, self._image_label):
            if label is not None:
                label.configure(bg=fill, fg=ink)
        self._outline(line, width, dash)


class CTkCheckBox(_Control, ctk.CTkCheckBox):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("height", 28)
        kwargs.update(checkbox_width=24, checkbox_height=24, corner_radius=2, border_width=1)
        super().__init__(*args, **kwargs)
        self._navigation()

    def invoke(self):
        if self._state != "disabled":
            self.toggle()

    def _paint(self):
        disabled = self._state == "disabled"
        fill = ("#444444" if disabled else ui.GOLD) if self._check_state else "#202020"
        edge = ui.EDGE if disabled else ui.LIGHT if self._over else "#757575"
        for tag, color in (("inner_parts", fill), ("border_parts", edge)):
            self._canvas.itemconfig(tag, fill=color, outline=color)
        self._canvas.itemconfig("checkmark", fill=ui.TEXT)
        # Draw one dashed edge on the existing perimeter. Never resize the
        # checkbox or display a second ring while the pointer is over it.
        canvas = self._canvas
        canvas.delete("check_focus")
        if self._focused and not (disabled or self._over):
            x, y = canvas.winfo_width() - 1, canvas.winfo_height() - 1
            r = round(self._apply_widget_scaling(self._corner_radius))
            if min(x, y) > 2 * r:
                canvas.create_line(r, 0, x-r, 0, x, r, x, y-r, x-r, y, r, y,
                                   0, y-r, 0, r, r, 0, fill=ui.LIGHT, width=1,
                                   dash=(3, 2), tags="check_focus")


class CTkOptionMenu(_Control, ctk.CTkOptionMenu):
    def __init__(self, *args, lines=1, **kwargs):
        kwargs.setdefault("height", 46 if lines > 1 else 28)
        kwargs.update(corner_radius=0, dynamic_resizing=False)
        super().__init__(*args, **kwargs)
        self._navigation()
        self._full_choice = ui.ControlHint(self, self._overflow_text)
        if lines > 1:
            self._text_label.configure(height=lines, justify="left")
            self._text_label.bind("<Configure>", self._wrap, add="+")
        tk.Misc.bind(self, "<Down>", lambda e: self._open_key(), add="+")

    def _overflow_text(self):
        label = self._text_label
        face = font.Font(root=self, font=label.cget("font"))
        value = self.get()
        return value if face.measure(value) > label.winfo_width() - 6 and not label.winfo_pixels(label.cget("wraplength")) else ""

    def _open_key(self):
        self.invoke()
        return "break"

    def _wrap(self, event):
        limit = max(1, event.width - 6)
        if self._text_label.winfo_pixels(self._text_label.cget("wraplength")) != limit:
            self._text_label.configure(wraplength=limit)

    def _paint(self):
        enabled = self._state != "disabled"
        self._canvas.itemconfig("inner_parts_right", fill="#282828" if enabled and self._over else "#202020")
        self._canvas.itemconfig("dropdown_arrow", fill=ui.LIGHT if enabled else ui.MUTED)
        self._outline(ui.LIGHT if enabled and self._focused else None, dash=True)

    def invoke(self):
        if self._state != "disabled":
            self._open_dropdown_menu()

    def _open_dropdown_menu(self):
        self._full_choice.hide()
        menu = self._dropdown_menu
        size = font.Font(root=self, font=menu.tk.call(menu._w, "cget", "-font")).metrics("linespace")
        self._ticks = [ui.tick(self, active, size) for active in (False, True)]
        for index, value in enumerate(self._values):
            menu.entryconfigure(index, image=self._ticks[value == self.get()], compound="left")
        menu.configure(activebackground="#393939", activeforeground=ui.TEXT)
        super()._open_dropdown_menu()
