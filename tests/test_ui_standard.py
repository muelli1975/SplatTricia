"""Contract tests for the pinned offline UI adapter and live Tk bindings."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "src/splattricia"


class StandardTests(unittest.TestCase):
    def test_pinned_adapters(self):
        for name, digest in {'ui_standard.py': '8b782b7d3ae011da81ac7cab3394893ba140e769d12f4370ed632835b963dc93', 'ui_ctk.py': '31e3e0441122efb616168635efc7298bb9dcf39db29f4ead33729ada13d4070b'}.items():
            data = (ADAPTER / name).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(sha256(data).hexdigest(), digest, name)

    def setUp(self):
        if self._testMethodName == "test_pinned_adapters":
            return
        try:
            import tkinter as tk
            from tkinter import ttk
        except ImportError as exc:
            self.skipTest(str(exc))
        self.tk, self.ttk = tk, ttk
        spec = spec_from_file_location("standard04", ADAPTER / "ui_standard.py")
        self.ui = module_from_spec(spec)
        spec.loader.exec_module(self.ui)

    def test_single_border_and_precedence(self):
        colors = self.ui.colors
        for role, edge, hot in (("normal", "#c6a95e", "#282828"),
                                ("start", "#c6a95e", "#c6a95e"),
                                ("danger", "#e58a8a", "#944545")):
            self.assertEqual(colors(role)[3], 1 if role == "normal" else 2)
            self.assertEqual(colors(role, focus=True)[1::2], (edge, 1))
            self.assertTrue(colors(role, focus=True)[4])
            self.assertEqual(colors(role, hover=True, focus=True), colors(role, hover=True))
            self.assertEqual(colors(role, hover=True)[0], hot)
            self.assertEqual(colors(role, True, True, True), colors("normal", disabled=True))

    def window(self):
        try:
            root = self.tk.Tk()
        except self.tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(root.destroy)
        self.errors = []
        root.report_callback_exception = lambda *args: self.errors.append(args)
        self.ui.install(root)
        return root

    def test_start_does_not_cancel_on_key_repeat(self):
        root = self.window()
        hits = []
        def change():
            hits.append(1)
            self.ui.action(button, "danger")
        button = self.ttk.Button(root, text="Start", command=change)
        self.ui.action(button, "start")
        button.pack()
        root.update()
        button.focus_force()
        root.update()
        before = button.winfo_geometry()
        for key in ("Return", "KP_Enter", "space"):
            count = len(hits)
            self.ui.action(button, "start")
            if key == "KP_Enter" and root.tk.call("tk", "windowingsystem") == "win32":
                # Both Enter keys use VK_RETURN. Only the keypad key has the
                # extended bit, which Tk event_generate cannot set on Windows.
                import ctypes
                from ctypes import wintypes
                post = ctypes.windll.user32.PostMessageW
                post.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
                post.restype = wintypes.BOOL
                for flags in (0x011C0001, 0x411C0001, 0x411C0001):
                    self.assertTrue(post(button.winfo_id(), 0x0100, 0x0D, flags))
                self.assertTrue(post(button.winfo_id(), 0x0101, 0x0D, 0xC11C0001))
            else:
                for _ in range(3):
                    button.event_generate("<KeyPress-" + key + ">")
                button.event_generate("<KeyRelease-" + key + ">")
            root.update()
            self.assertEqual(len(hits) - count, 1, key)
        self.assertEqual(len(hits), 3)
        button.state(["disabled"])
        button.event_generate("<KeyPress-space>")
        root.update()
        self.assertEqual(len(hits), 3)
        self.assertEqual(before, button.winfo_geometry())
        self.assertFalse(self.errors, self.errors)

    def test_long_popup_preserves_selection(self):
        root = self.window()
        if root.tk.call("tk", "windowingsystem") == "aqua":
            self.skipTest("Native popup")
        labels = ("Deutsch", "4  Cosima AnaglyphType=3 (Gerhard P. Herbig)")
        box = self.ttk.Combobox(root, values=labels, width=12, state="readonly")
        box.current(1)
        box.pack()
        root.update()
        root.tk.call("ttk::combobox::Post", box)
        root.update()
        lb = str(box) + ".popdown.f.l"
        try:
            self.assertEqual(root.tk.call(lb, "get", 1), "✓  " + labels[1])
            x, _, width, _ = root.tk.call(lb, "bbox", 1)
            self.assertLessEqual(x + width, root.tk.call("winfo", "width", lb))
            self.assertEqual(box.get(), labels[1])
            self.assertEqual(tuple(box.cget("values")), labels)
        finally:
            root.tk.call("ttk::combobox::Unpost", box)
        self.assertFalse(self.errors, self.errors)

    def test_widget_focus_hover_and_checkbox(self):
        try:
            import customtkinter as ctk
        except ImportError as exc:
            self.skipTest(str(exc))
        if not hasattr(ctk, "set_appearance_mode"):
            self.skipTest("Logic-only test double")
        from importlib import import_module
        import sys
        sys.path.insert(0, str(ADAPTER.parent))
        try:
            controls = import_module(ADAPTER.name + ".ui_ctk")
        finally:
            sys.path.pop(0)
        try:
            root = ctk.CTk()
        except self.tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(root.destroy)
        self.ui.install(root)
        errors = []
        root.report_callback_exception = lambda *args: errors.append(args)
        first = controls.CTkButton(root, role="start", text="Start")
        disabled = controls.CTkButton(root, role="danger", state="disabled")
        check = controls.CTkCheckBox(root, text="Option")
        for widget in (first, disabled, check):
            widget.pack()
        root.update()
        self.tk.Misc.focus_force(first)
        root.update()
        first._canvas.event_generate("<Leave>")
        root.update()
        size = first.winfo_geometry()
        self.assertIs(first.tk_focusNext(), check)
        self.assertTrue(first._canvas.itemcget("standard04", "dash"))
        first._canvas.event_generate("<Enter>")
        root.update()
        self.assertEqual(first._text_label.cget("bg"), "#c6a95e")
        first.configure(role="danger")
        self.assertEqual(first._text_label.cget("bg"), "#944545")
        first._canvas.event_generate("<Leave>")
        root.update()
        self.assertEqual(first._canvas.itemcget("standard04", "outline"), "#e58a8a")
        self.assertEqual(first.winfo_geometry(), size)
        self.tk.Misc.focus_force(check)
        root.update()
        check.event_generate("<KeyPress-space>")
        check.event_generate("<KeyRelease-space>")
        root.update()
        self.assertEqual(check.get(), 1)
        self.assertFalse(errors, errors)
