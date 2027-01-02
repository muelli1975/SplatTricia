"""Measure the rendered perimeter independently of the application's color constants."""
import os
import tkinter as tk
from unittest.mock import patch
from importlib import import_module

FIELD = (51, 51, 51)
MENU = (85, 85, 85)


def check_edge(test, root, widget, color, scale):
    from PIL import ImageGrab
    root.update()
    name = str(widget)
    x, y, w, h = (int(root.tk.call("winfo", key, name))
                  for key in ("rootx", "rooty", "width", "height"))
    test.assertGreater(min(w, h), 8)
    options = {}
    if root.tk.call("tk", "windowingsystem") == "x11":
        options["xdisplay"] = os.environ["DISPLAY"]
    elif root.tk.call("tk", "windowingsystem") == "win32":
        import ctypes
        ctypes.windll.dwmapi.DwmFlush()
        options["include_layered_windows"] = True
    image = ImageGrab.grab((x, y, x + w, y + h), **options).convert("RGB")
    # Sample each side away from corners, including the arrow/scrollbar side.
    for u, v, dx, dy in ((0, h//2, 1, 0), (w-1, h//2, -1, 0),
                         (w//2, 0, 0, 1), (w//2, h-1, 0, -1)):
        edge = image.getpixel((u, v))
        inner = image.getpixel((u+dx, v+dy))
        detail = (name, scale, u, v, edge, inner)
        test.assertEqual(edge, color, detail)
        test.assertNotEqual(inner, color, detail)


def check_cascade(test, root, scale):
    if root.tk.call("tk", "windowingsystem") != "x11":
        return  # Tk delegates the outer edge to Windows and macOS.
    parent = tk.Menu(root, tearoff=False, background="#181818")
    child = tk.Menu(parent, tearoff=False, background="#181818", borderwidth=0)
    child.add_command(label="Voreinstellung")
    parent.add_cascade(label="Preset", menu=child)
    try:
        for _ in range(2):
            parent.post(50, 50)
            check_edge(test, root, parent, MENU, scale)
            parent.activate(0)
            root.tk.call(parent, "postcascade", 0)
            check_edge(test, root, child, MENU, scale)
            parent.unpost()
            root.update()
    finally:
        parent.destroy()


def check_field(test, root, field, scale):
    root.update()
    size = field.winfo_geometry()
    original = field.get()
    for state in ("normal", "disabled", "normal"):
        field.configure(state=state)
        check_edge(test, root, field._canvas, FIELD, scale)
        test.assertEqual(field.winfo_geometry(), size)
    field._canvas.event_generate("<Enter>")
    check_edge(test, root, field._canvas, FIELD, scale)
    field._canvas.event_generate("<Leave>")
    root._keyboard_navigation = True
    target = getattr(field, "_entry", field)
    tk.Misc.focus_force(target)
    root.update()
    canvas = field._canvas
    test.assertEqual(canvas.itemcget("field_edge", "outline"), "#c6a95e")
    test.assertEqual(float(canvas.itemcget("field_edge", "width")), 1)
    test.assertEqual(bool(canvas.itemcget("field_edge", "dash")), target is field)
    root._keyboard_navigation = False
    root.focus_force()
    check_edge(test, root, canvas, FIELD, scale)
    menu = field._dropdown_menu
    for _ in range(2):
        if root.tk.call("tk", "windowingsystem") == "x11":
            field._open_dropdown_menu()
            try:
                check_edge(test, root, menu, MENU, scale)
            finally:
                menu.unpost()
                menu.grab_release()
                root.update()
        else:
            # Modal native menus. Verify what we pass to Tk, not how the OS renders it.
            with patch.object(menu, "open") as post:
                field._open_dropdown_menu()
                post.assert_called_once()
            if root.tk.call("tk", "windowingsystem") == "win32":
                test.assertEqual(int(str(menu.cget("borderwidth"))), 0)
        test.assertEqual(str(menu.cget("activebackground")).lower(), "#282828")
        test.assertEqual(str(menu.cget("activeforeground")).lower(), "#f2f2f2")
        test.assertEqual(str(menu.cget("disabledforeground")).lower(), "#727272")
        for index, value in enumerate(field.cget("values")):
            icon = menu._choice_icons[value == original]
            test.assertEqual(str(menu.entrycget(index, "image")), str(icon))
        test.assertEqual(original, field.get())


def run(test, root, package):
    import customtkinter as ctk
    controls = import_module(package + ".ui_ctk")
    root.geometry("480x360+20+20")
    root.lift()
    root.focus_force()
    controls.ui.install(root, ctk_theme=ctk.ThemeManager.theme)
    root.update()
    for scale in (1, 1.25, 1.5):
        ctk.set_widget_scaling(scale)
        with test.subTest(scale=scale):
            fields = [controls.CTkOptionMenu(root, values=["Deutsch", "English"],
                                             width=185, fg_color="#181818")]
            if hasattr(controls, "CTkComboBox"):
                fields.append(controls.CTkComboBox(root, values=["_sbs", "_cs"],
                                                    width=185, fg_color="#181818"))
            for field in fields:
                field.pack(pady=5)
                check_field(test, root, field, scale)
                field.destroy()
            check_cascade(test, root, scale)
