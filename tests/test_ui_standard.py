"""Contract tests for the pinned offline UI adapter and live Tk bindings."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "src/splattricia"


class StandardTests(unittest.TestCase):
    @staticmethod
    def close_ctk(root):
        # Each test owns a separate Tcl interpreter. Timers survive destruction
        # of the widgets that registered their Python callback commands.
        try:
            for timer in root.tk.splitlist(root.tk.call("after", "info")):
                root.tk.call("after", "cancel", timer)
        finally:
            root.destroy()


    def test_main_scrollbar_follows_available_height(self):
        import json
        import os
        import sys
        import tempfile
        from unittest.mock import patch

        try:
            import customtkinter as ctk
        except ImportError as exc:
            self.skipTest(str(exc))
        if not hasattr(ctk, "set_appearance_mode"):
            self.skipTest("Logic-only test double")
        if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
            self.skipTest("Tk display unavailable")
        with patch.object(sys, 'path', [str(ADAPTER.parent), *sys.path]):
            from splattricia.gui import SplatTriciaApp

        for lang in ('de', 'en'):
            with tempfile.TemporaryDirectory() as temp:
                (Path(temp) / 'settings.json').write_text(json.dumps({'language': lang}))
                app = SplatTriciaApp(Path(temp))
                errors = []
                app.report_callback_exception = lambda *args: errors.append(args)
                try:
                    self.assertEqual(app.translator.locale, lang)
                    for scale in (1, 1.25, 1.5):
                        ctk.set_widget_scaling(scale)
                        ctk.set_window_scaling(scale)
                        # CTk temporarily pins both size limits during a scale change.
                        # Wait for the real resize range before requesting the next geometry.
                        for _ in range(60):
                            app.update()
                            if self.tk.Wm.wm_minsize(app) != self.tk.Wm.wm_maxsize(app):
                                break
                            tick = ctk.BooleanVar(master=app, value=False)
                            app.after(50, lambda: tick.set(True))
                            app.wait_variable(tick)
                        else:
                            self.fail('Window remained locked after scaling')
                        # Allow a deliberately short client area in this disposable window
                        # to exercise overflow even when every normal layout fits.
                        app.minsize(1200, 560)
                        for width, height in ((1280, 880), (1200, 700), (1200, 560), (1280, 880)):
                            app.geometry(f'{width}x{height}')
                            settled = ctk.BooleanVar(master=app, value=False)
                            app.after(350, lambda: settled.set(True))
                            app.wait_variable(settled)
                            app.update()
                            actual = (app.winfo_width(), app.winfo_height())
                            self.assertEqual(actual, (round(width * scale), round(height * scale)))
                            required = app.main_area.winfo_reqheight()
                            visible = app.main_canvas.winfo_height()
                            shown = bool(app.main_scrollbar.winfo_ismapped())
                            print('VIEWPORT', lang, scale, actual, required, visible, shown, flush=True)
                            self.assertEqual(shown, required > visible)
                            if height == 560:
                                self.assertTrue(shown)
                            if height == 880:
                                self.assertFalse(shown)
                                self.assertEqual(app.main_canvas.yview(), (0.0, 1.0))
                            if shown:
                                app.main_canvas.yview_moveto(1)
                                app.update_idletasks()
                                self.assertEqual(app.main_canvas.yview()[1], 1.0)
                    self.assertFalse(errors, errors)
                finally:
                    ctk.set_widget_scaling(1)
                    ctk.set_window_scaling(1)
                    self.close_ctk(app)

    def test_output_dialog_reopens_on_an_available_monitor(self):
        import sys
        from importlib import import_module
        try:
            import customtkinter as ctk
        except ImportError as exc:
            self.skipTest(str(exc))
        if not hasattr(ctk, "set_appearance_mode"):
            self.skipTest("Logic-only test double")
        sys.path.insert(0, str(ADAPTER.parent))
        try:
            origin = import_module(ADAPTER.name + ".ui_standard").dialog_origin
        finally:
            sys.path.pop(0)
        main = (0, 0, 1920, 1040)
        left = (-1600, -180, 0, 800)
        def both(x, y):
            return left if x < 0 else main
        owner = (880, 480)
        saved = (-860, -120)
        self.assertEqual(origin(both, owner, (500, 400), None), (630, 280))
        self.assertEqual(origin(both, owner, (500, 400), saved), saved)
        self.assertEqual(origin(lambda x, y: main, owner, (500, 400), saved), (630, 280))
        self.assertEqual(origin(both, owner, (900, 600), saved), (430, 180))
        self.assertEqual(origin(both, (-80, 740), (500, 400), None), (-512, 360))

    def test_output_format_draft_and_layout(self):
        import sys
        from importlib import import_module
        try:
            import customtkinter as ctk
        except ImportError as exc:
            self.skipTest(str(exc))
        if not hasattr(ctk, "set_appearance_mode"):
            self.skipTest("Logic-only test double")
        try:
            root = ctk.CTk()
        except self.tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(self.close_ctk, root)
        callback_errors = []
        root.report_callback_exception = lambda *args: callback_errors.append(args)
        self.addCleanup(self.assertEqual, callback_errors, [])
        sys.path.insert(0, str(ADAPTER.parent))
        try:
            mod = import_module(ADAPTER.name + ".photo_dialog")
            import_module(ADAPTER.name + ".titlebar").install_tk_titlebars(root)
        finally:
            sys.path.pop(0)
        root.app_dir = ROOT
        mod.ui.install(root, ctk_theme=ctk.ThemeManager.theme)
        root.geometry("800x600")
        root.update()
        for scale in (1, 1.25, 1.5):
            ctk.set_widget_scaling(scale)
            self.addCleanup(ctk.set_widget_scaling, 1)
            for lang in ('de', 'en'):
                saved = []
                opts = mod.Photos(sbs='png16', enabled=False, sbs_suffix='_cs')
                def show():
                    dialog = mod.PhotoDialog(root, lang, opts, dict(gray=True, cross=True, depth=True, append=True),
                                             lambda *args: saved.append(args))
                    root.update()
                    return dialog
                if __package__:
                    from .tk_opening import observe_tk
                else:
                    from tk_opening import observe_tk
                with observe_tk(root, mod.PhotoDialog):
                    dlg = show()
                if root.tk.call("tk", "windowingsystem") == "x11":
                    if __package__:
                        from .choice_edges import check_edge, FIELD
                    else:
                        from choice_edges import check_edge, FIELD
                    for item in (dlg.sbs, dlg.mode, dlg.ana, dlg.cross, *dlg.entries.values()):
                        check_edge(self, root, item._canvas, FIELD, scale)
                if sys.platform == "win32":
                    if __package__:
                        from .ui_icons import check_icon
                    else:
                        from ui_icons import check_icon
                    frame = int(str(dlg.tk.call('wm', 'frame', dlg)), 0)
                    check_icon(frame, 'SplatTricia', round(96 * scale), 'photo-open-' + lang)
                    # CTk queues its default icon approximately 200 ms after opening.
                    done = self.tk.BooleanVar(master=root, value=False)
                    root.after(350, done.set, True)
                    root.wait_variable(done)
                    check_icon(frame, 'SplatTricia', round(96 * scale), 'photo-settled-' + lang)
                for w in (dlg.sbs, dlg.ana_box, dlg.mode, dlg.ana, dlg.cross, dlg.entries['cross_suffix'],
                          dlg.reset_button, dlg.cancel_button, dlg.apply_button):
                    x = w.winfo_rootx() - dlg.winfo_rootx()
                    y = w.winfo_rooty() - dlg.winfo_rooty()
                    self.assertGreaterEqual(x, 0)
                    self.assertGreaterEqual(y, 0)
                    self.assertLessEqual(x + w.winfo_width(), dlg.winfo_width())
                    self.assertLessEqual(y + w.winfo_height(), dlg.winfo_height())
                self.assertLess(dlg.mode.winfo_rootx() + dlg.mode.winfo_width(), dlg.ana.winfo_rootx())
                for control in dlg.winfo_children():
                    if isinstance(control, ctk.CTkCheckBox):
                        self.assertEqual(control.cget('corner_radius'), 2)
                    elif isinstance(control, (ctk.CTkEntry, ctk.CTkComboBox, ctk.CTkOptionMenu)):
                        self.assertEqual(control.cget('corner_radius'), 0)
                self.assertEqual(dlg.ana.cget('state'), 'disabled')
                dlg.reset_button.invoke()
                # Close before deferred work fires, then immediately reuse the same UI.
                sibling = root.after(60000, lambda: None)
                pending = [dlg.after(60000, lambda: None), dlg.sbs.after(60000, lambda: None)]
                dlg.cancel_button.invoke()
                timers = root.tk.splitlist(root.tk.call("after", "info"))
                self.assertTrue(set(pending).isdisjoint(timers))
                self.assertIn(sibling, timers)
                root.after_cancel(sibling)
                self.assertFalse(saved)
                dlg = show()
                dlg.apply_button.invoke()
                self.assertEqual(saved[0][0], opts)
                dlg = show()
                dlg.reset_button.invoke()
                dlg.apply_button.invoke()
                self.assertEqual(saved[-1][0], mod.Photos())
                self.assertFalse(any(saved[-1][1].values()))

    def test_spacing_roles(self):
        ui = self.ui
        self.assertEqual((ui.GAP_LABEL, ui.GAP_CONTROL, ui.INSET, ui.GAP_SECTION), (4, 8, 12, 16))
        self.assertEqual(2 * ui.HALF_CONTROL, ui.GAP_CONTROL)
        self.assertEqual(2 * ui.HALF_SECTION, ui.GAP_SECTION)

    def test_control_hints_and_escape(self):
        root = self.window()
        field = self.ttk.Entry(root)
        field.pack()
        root.update()
        field.focus_force()
        root.update()
        seen = []
        root.bind("<Escape>", lambda e: seen.append("escaped"))
        hint = self.ui.ControlHint(field, "Bildgröße")
        hint.schedule()
        self.assertIsNotNone(hint.timer)
        hint.hide()
        self.assertIsNone(hint.timer)
        hint.show()
        root.update()
        self.assertIs(root.focus_get(), field)
        label = hint.window.winfo_children()[0]
        self.assertEqual(label.cget("background"), "#303030")
        self.assertEqual(label.cget("highlightbackground"), "#858585")
        hint.leave()
        hint.stay()
        self.assertIsNone(hint.bridge)
        field.event_generate("<Escape>")
        root.update()
        self.assertIsNone(hint.window)
        self.assertEqual(seen, [])
        field.event_generate("<Escape>")
        root.update()
        self.assertEqual(seen, ["escaped"])
        self.assertFalse(self.errors, self.errors)

    def test_hint_work_area_and_distance(self):
        origin = self.ui.hint_origin
        self.assertEqual(origin((-1600, 0, 0, 850), (-60, 810, 50, 28), (320, 84), 6),
                         (-320, 720))
        self.assertEqual(origin((0, -900, 1600, 0), (60, -850, 90, 42), (480, 90), 9),
                         (60, -799))

    def test_input_edge_across_focus_hover_and_disable(self):
        import sys
        from importlib import import_module
        try:
            import customtkinter as ctk
        except ImportError as exc:
            self.skipTest(str(exc))
        if not hasattr(ctk, "set_widget_scaling"):
            self.skipTest("Requires real customtkinter")
        try:
            root = ctk.CTk()
        except self.tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(self.close_ctk, root)
        sys.path.insert(0, str(ADAPTER.parent))
        try:
            widgets = import_module(ADAPTER.name + ".ui_ctk")
        finally:
            sys.path.pop(0)
        classes = [widgets.CTkEntry]
        if hasattr(widgets, "CTkComboBox"):
            classes.append(widgets.CTkComboBox)
        for cls in classes:
            field = cls(root, width=100, height=28)
            field.pack()
            root.focus_force()
            root.update()
            entry = field._entry
            size = field.winfo_geometry(), entry.winfo_geometry()
            def check(color):
                root.update()
                self.assertEqual(size, (field.winfo_geometry(), entry.winfo_geometry()))
                canvas = field._canvas
                self.assertEqual(len(canvas.find_withtag("field_edge")), 1)
                self.assertEqual(canvas.itemcget("field_edge", "outline"), color)
                self.assertEqual(float(canvas.itemcget("field_edge", "width")), 1)
                self.assertEqual(field.cget("border_width"), 1)
            check(self.ui.EDGE)
            entry.event_generate("<Enter>")
            check(self.ui.EDGE)
            entry.focus_force()
            check(self.ui.LIGHT)
            field.configure(state="disabled")
            check(self.ui.EDGE)
            root.focus_force()
            field.configure(state="normal")
            check(self.ui.EDGE)

    def test_pinned_adapters(self):
        for name, digest in {'ui_standard.py': '527e7cc0aa8a82431cdd0a4ed6bf648ee34a6c8d621eecdc0ceee900142c2543', 'ui_ctk.py': '22d425960fa79f7a8769519ed01c77838f5fea7226484b7b4ab734ed0f2878ce'}.items():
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

    def test_initial_size_leaves_placement_to_the_system(self):
        import ctypes
        from unittest.mock import Mock, patch
        window = Mock()
        window.tk.call.return_value = 'win32'
        with patch.object(ctypes, 'windll', create=True) as dll, \
                patch.object(self.ui, 'work_area', return_value=(20, 10, 1920, 1000)):
            dll.user32.GetSystemMetrics.return_value = 10
            self.ui.fit_window(window, 800, 600, (640, 480))
        window.geometry.assert_called_once_with('800x600')

    def test_dialog_placement_is_local_to_session_and_dialog(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        owner = Mock()
        owner.winfo_rootx.return_value, owner.winfo_rooty.return_value = 100, 100
        owner.winfo_width.return_value, owner.winfo_height.return_value = 600, 400
        root = SimpleNamespace()
        def create(session, kind):
            child = Mock(spec=self.tk.Toplevel)
            child.master = Mock()
            child.master.winfo_toplevel.return_value = owner
            child._root.return_value = session
            child.wm_state.return_value = 'normal'
            child.winfo_ismapped.return_value = True
            self.ui.place_dialog(child, kind, (300, 200))
            return child
        with patch.object(self.ui, 'hint_area', return_value=(0, 0, 1200, 800)) as area, \
                patch.object(self.ui, 'logical_px', side_effect=lambda w, n: n), \
                patch.object(self.tk.Misc, 'bind') as bind, patch.object(self.tk.Wm, 'wm_geometry') as geometry:
            first = create(root, 'help')
            geometry.assert_called_once_with(first, '+250+200')
            remember = bind.call_args.args[2]
            first.winfo_x.return_value, first.winfo_y.return_value = 50, 70
            remember(SimpleNamespace(widget=first))
            first.winfo_x.return_value = 80
            remember(SimpleNamespace(widget=owner))
            again = create(root, 'help')
            geometry.assert_called_with(again, '+50+70')
            other = create(root, 'settings')
            geometry.assert_called_with(other, '+250+200')
            new = create(SimpleNamespace(), 'help')
            geometry.assert_called_with(new, '+250+200')
            area.side_effect = lambda w, x, y: (-1000, 0, 0, 800) if x < 0 else (0, 0, 1200, 800)
            first.winfo_x.return_value = -500
            remember(SimpleNamespace(widget=first))
            left = create(root, 'help')
            geometry.assert_called_with(left, '+-500+70')
            area.side_effect = None
            fallback = create(root, 'help')
            geometry.assert_called_with(fallback, '+250+200')

    def test_owned_dialog_centers_then_reopens_at_moved_position(self):
        root = self.window()
        root.geometry('420x300+80+70')
        root.update()

        def show():
            child = self.tk.Toplevel(root)
            child.withdraw()
            child.transient(root)
            child.geometry('200x100')
            self.ui.place_dialog(child, 'sample', (200, 100))
            child.deiconify()
            child.update()
            return child

        dialog = show()
        # With a window manager the frame wraps the client on three sides and above.
        for actual, expected, tolerance in (
                (dialog.winfo_x(), root.winfo_rootx() + 110, 16),
                (dialog.winfo_y(), root.winfo_rooty() + 100, 40)):
            self.assertLessEqual(abs(actual - expected), tolerance)
        dialog.geometry('+40+55')
        dialog.update()
        moved = (dialog.winfo_x(), dialog.winfo_y())
        dialog.destroy()
        reopened = show()
        self.assertEqual((reopened.winfo_x(), reopened.winfo_y()), moved)
        self.assertFalse(self.errors, self.errors)

    def test_work_area_includes_caption_and_taskbar(self):
        for scale, bottom in ((1, 1032), (1.25, 1020), (1.5, 1008)):
            bounds = (20, 10, 1920, bottom)
            w, h = self.ui.fit_bounds(bounds, (1480, 980), scale, (24, 80))
            self.assertGreater(w, 0)
            self.assertGreater(h, 0)
            self.assertLessEqual(round(w * scale) + 24, 1900)
            self.assertLessEqual(round(h * scale) + 80, bottom - 10)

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

    def test_header_pixels_and_control_fonts(self):
        root = self.window()
        # Tk can share display scaling with the next interpreter on X11.
        self.addCleanup(root.tk.call, "tk", "scaling", root.tk.call("tk", "scaling"))
        for dpi in (96, 120, 144):
            root.tk.call("tk", "scaling", dpi / 72)
            self.assertEqual(self.ui.heading_font(root)[1:], (-round(26 * dpi / 96), "bold"))
            self.assertEqual(self.ui.heading_font(root, subtitle=True)[1:], (-round(14 * dpi / 96), "normal"))
        for compact, points in ((False, 10), (True, 9)):
            self.ui.control_fonts(root, compact=compact)
            for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
                self.assertEqual(int(root.tk.call("font", "configure", name, "-size")), points)
        theme = {"CTkFont": {"size": 11, "weight": "bold"}}
        self.ui.control_fonts(root, ctk_theme=theme)
        self.assertEqual(theme["CTkFont"]["size"], 13)
        self.assertEqual(theme["CTkFont"]["weight"], "normal")

    def test_control_palette_and_symbol_geometry(self):
        root = self.window()
        style = self.ttk.Style(root)
        style.theme_use("clam")
        bar = self.ttk.Scrollbar(root)
        bar.set(.2, .5)
        symbol = self.ttk.Button(root, text="ⓘ")
        bar.pack()
        symbol.pack()
        root.update()
        size = (bar.winfo_reqwidth(), bar.winfo_reqheight(), symbol.winfo_geometry())
        self.ui.control_colors(style, numbers=True)
        for name in ("Vertical.TScrollbar", "Horizontal.TScrollbar", "Dialog.Vertical.TScrollbar"):
            for state, ink in (((), "#555555"), (("active",), "#737373"),
                               (("pressed",), "#808080"), (("disabled", "active"), "#282828"),
                               (("disabled", "pressed"), "#282828")):
                self.assertEqual(style.lookup(name, "background", state), ink)
                arrow = "#727272" if "disabled" in state else "#c6a95e"
                self.assertEqual(style.lookup(name, "arrowcolor", state), arrow)
        for name in ("TCombobox", "TMenubutton", "TSpinbox"):
            self.assertEqual(style.lookup(name, "arrowcolor"), self.ui.LIGHT)
            self.assertEqual(style.lookup(name, "arrowcolor", ("disabled",)), self.ui.MUTED)
        self.assertEqual(style.lookup("TSpinbox", "background", ("active",)), "#404040")
        for state in ("focus", "active", "disabled"):
            symbol.state([state])
            root.update()
            self.assertEqual(size, (bar.winfo_reqwidth(), bar.winfo_reqheight(), symbol.winfo_geometry()))
        self.assertEqual(symbol.cget("text"), "ⓘ")
        self.assertFalse(self.errors, self.errors)

    def press_and_repeat(self, root, button, key):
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
            self.press_and_repeat(root, button, key)
            self.assertEqual(len(hits) - count, 1, key)
        self.assertEqual(len(hits), 3)
        button.state(["disabled"])
        button.event_generate("<KeyPress-space>")
        root.update()
        self.assertEqual(len(hits), 3)
        self.assertEqual(before, button.winfo_geometry())
        self.assertFalse(self.errors, self.errors)

    def dialog_module(self):
        from importlib import import_module
        import sys
        sys.path.insert(0, str(ADAPTER.parent))
        self.addCleanup(sys.path.pop, 0)
        return import_module(ADAPTER.name + ".dialog_buttons")

    def test_dialog_actions_do_not_reconfigure_existing_styles(self):
        from unittest.mock import patch
        buttons = self.dialog_module()
        root = self.window()
        style = self.ttk.Style(root)
        style.theme_use("clam")
        dialog = self.tk.Toplevel(root)
        first = buttons.DialogButton(dialog, text="Schließen")
        first.pack()
        root.update()
        writes = []
        configure = self.ttk.Style.configure

        def observe(instance, name, *args, **kw):
            if kw:
                writes.append((name, kw))
            return configure(instance, name, *args, **kw)

        with patch.object(self.ttk.Style, "configure", observe):
            second = buttons.DialogButton(dialog, text="Schließen")
            second.pack()
            root.update()
        self.assertEqual(writes, [])
        self.assertEqual(first.cget("style"), second.cget("style"))
        self.assertEqual((first.winfo_reqwidth(), first.winfo_reqheight()),
                         (second.winfo_reqwidth(), second.winfo_reqheight()))
        self.assertEqual(self.errors, [])

    def test_dialog_actions(self):
        buttons = self.dialog_module()
        root = self.window()
        style = self.ttk.Style(root)
        style.theme_use("clam")
        top = self.tk.Toplevel(root)
        top.geometry("+40+40")
        hits = []
        for source in ("Input.TButton", "", "Primary.TButton", "Dialog.TButton"):
            button = buttons.DialogButton(top, text="Übernehmen", style=source,
                                          command=lambda: hits.append(1))
            top.withdraw()
            button.pack()
            top.update_idletasks()
            before = (button.winfo_reqwidth(), button.winfo_reqheight())
            top.deiconify()
            root.update()
            self.assertEqual(before, (button.winfo_reqwidth(), button.winfo_reqheight()))
            name = button.cget("style")
            self.assertEqual(style.layout(name)[0][0], "Standard04.normal")
            self.assertEqual(button.bindtags()[:2], ("DesktopNavigation", "Standard04Keys"))
            self.assertEqual(button.bindtags().count("Standard04Keys"), 1)
            self.assertEqual(name, "DialogAction.TButton")
            self.assertNotIn("DialogAction.border", style.element_names())
            for event in ("<ButtonPress-1>", "<FocusOut>", "<KeyPress>"):
                self.assertFalse(button.bind(event), event)
            self.assertEqual(int(style.lookup(name, "width")), -11)
            self.assertEqual(tuple(map(int, root.tk.splitlist(style.lookup(name, "padding")))), (9, 5))
            size = (button.winfo_width(), button.winfo_height())
            print("DIALOG_METRICS", source or "default", size, style.lookup(name, "font"))
            button.focus_force()
            root.update()
            for state, color in (((), self.ui.TEXT), (("focus",), self.ui.TEXT),
                                 (("active",), self.ui.TEXT), (("disabled", "active"), self.ui.MUTED)):
                self.assertEqual(style.lookup(name, "foreground", state), color)
                button.state(["!active", "!disabled", *state])
                root.update()
                self.assertEqual(size, (button.winfo_width(), button.winfo_height()))
            for disabled in (False, True):
                button.state(["disabled" if disabled else "!disabled", "!active"])
                for key in ("Return", "KP_Enter", "space"):
                    count = len(hits)
                    self.press_and_repeat(root, button, key)
                    self.assertEqual(len(hits) - count, int(not disabled), (source, key))
            button.destroy()
        self.assertFalse(self.errors, self.errors)

    def test_dialog_actions_without_application(self):
        buttons = self.dialog_module()
        try:
            root = self.tk.Tk()
        except self.tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(root.destroy)
        top = self.tk.Toplevel(root)
        hits = []
        button = buttons.DialogButton(top, text="OK", command=lambda: hits.append(1))
        button.pack()
        top.update()
        button.focus_force()
        top.update()
        self.assertNotIn("Standard04Keys", button.bindtags())
        for disabled in (False, True):
            button.state(["disabled" if disabled else "!disabled"])
            for key in ("Return", "space"):
                count = len(hits)
                button.event_generate("<KeyPress-%s>" % key)
                button.event_generate("<KeyRelease-%s>" % key)
                root.update()
                self.assertEqual(len(hits) - count, int(not disabled))

    def test_rendered_choice_edges(self):
        import sys
        if __package__:
            from .choice_edges import run
        else:
            from choice_edges import run
        if sys.platform == "darwin":
            self.skipTest("Native Aqua menus and screen recording permissions")
        try:
            import customtkinter as ctk
        except ImportError as exc:
            self.skipTest(str(exc))
        if not hasattr(ctk, "set_widget_scaling"):
            self.skipTest("Logic-only test double")
        try:
            root = ctk.CTk()
        except self.tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(self.close_ctk, root)
        self.addCleanup(ctk.set_widget_scaling, 1)
        errors = []
        root.report_callback_exception = lambda *args: errors.append(args)
        self.addCleanup(self.assertEqual, errors, [])
        paths = sys.path[:]
        self.addCleanup(sys.path.__setitem__, slice(None), paths)
        sys.path[:0] = [str(ROOT / "src"), str(ADAPTER)]
        run(self, root, "splattricia")

    def test_menu_edges_on_both_levels(self):
        self.assertEqual(self.ui.MENU_EDGE, "#555555")
        root = self.window()
        if root.tk.call("tk", "windowingsystem") != "x11":
            self.skipTest("Native popup perimeter")
        menu = self.tk.Menu(root, tearoff=False)
        sub = self.tk.Menu(menu, tearoff=False, borderwidth=0)
        calls = []
        sub.add_command(label="Preset", command=lambda: calls.append(1))
        menu.add_cascade(label="Laden", menu=sub)
        root.update()
        for _ in range(2):
            menu.post(50, 50)
            root.update()
            try:
                menu.activate(0)
                root.tk.call(menu, "postcascade", 0)
                root.update()
                for level in (menu, sub):
                    self.assertTrue(level.winfo_ismapped())
                    self.assertEqual(level.index("end"), 0)
                    self.assertEqual(int(str(level.cget("borderwidth"))), 1)
                    for side in ("top", "bottom", "left", "right"):
                        edge = str(level) + ".edge_" + side
                        self.assertEqual(root.tk.call(edge, "cget", "-background"), "#555555")
                        dim = "height" if side in ("top", "bottom") else "width"
                        self.assertEqual(root.tk.call("winfo", dim, edge), 1)
                sub.invoke(0)
            finally:
                menu.unpost()
                root.update()
        self.assertEqual(calls, [1, 1])
        self.assertFalse(self.errors, self.errors)

    def test_long_popup_preserves_selection(self):
        root = self.window()
        if root.tk.call("tk", "windowingsystem") == "aqua":
            self.skipTest("Native popup")
        style = self.ttk.Style(root)
        self.ui.control_colors(style)
        labels = ("Deutsch", "4  Cosima AnaglyphType=3 (Gerhard P. Herbig)")
        box = self.ttk.Combobox(root, values=labels, width=12, state="readonly")
        box.current(1)
        box.pack()
        root.update()
        root.tk.call("ttk::combobox::Post", box)
        root.update()
        lb = str(box) + ".popdown.f.l"
        try:
            frame = lb.removesuffix(".l")
            role = root.tk.call(frame, "cget", "-style")
            self.assertEqual(style.lookup(role, "background"), "#555555")
            self.assertEqual(root.tk.call("winfo", "x", lb), 1)
            self.assertEqual(root.tk.call("winfo", "y", lb), 1)
            self.assertEqual(root.tk.call(lb, "get", 1), "✓  " + labels[1])
            x, _, width, _ = root.tk.call(lb, "bbox", 1)
            self.assertLessEqual(x + width, root.tk.call("winfo", "width", lb))
            self.assertNotEqual(root.tk.call(lb, "itemcget", 1, "-selectforeground"),
                                root.tk.call(lb, "itemcget", 1, "-selectbackground"))
            self.assertEqual(box.get(), labels[1])
            self.assertEqual(tuple(box.cget("values")), labels)
        finally:
            root.tk.call("ttk::combobox::Unpost", box)
        self.assertFalse(self.errors, self.errors)

    def test_focused_path_returns_to_visible_canvas(self):
        import sys
        from importlib import import_module
        try:
            import customtkinter as ctk
        except ImportError as exc:
            self.skipTest(str(exc))
        if not hasattr(ctk, "set_appearance_mode"):
            self.skipTest("Logic-only test double")
        sys.path.insert(0, str(ADAPTER.parent))
        try:
            gui = import_module(ADAPTER.name + ".gui")
        finally:
            sys.path.pop(0)
        try:
            root = ctk.CTk()
        except self.tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(self.close_ctk, root)
        canvas = self.tk.Canvas(root, height=100, width=300, highlightthickness=0)
        canvas.pack()
        panel = self.tk.Frame(canvas, width=300, height=450)
        canvas.create_window(0, 0, window=panel, anchor="nw")
        field = gui.ui_widgets.CTkEntry(panel)
        field.place(x=12, y=12)
        root.update()
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.yview_moveto(1)
        root.update()
        self.assertLess(field.winfo_rooty()+field.winfo_height(), canvas.winfo_rooty())
        field._entry.focus_force()
        root.update()
        self.assertIs(root.focus_get(), field._entry)
        top = field.winfo_rooty()-canvas.winfo_rooty()
        self.assertGreaterEqual(top, 0)
        self.assertLessEqual(top+field.winfo_height(), canvas.winfo_height())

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
        self.addCleanup(self.close_ctk, root)
        self.ui.install(root)
        errors = []
        root.report_callback_exception = lambda *args: errors.append(args)
        first = controls.CTkButton(root, role="start", text="Start")
        disabled = controls.CTkButton(root, role="danger", state="disabled")
        # Tk accepts the return value of a -takefocus callback verbatim.
        # An enabled child of an unmounted frame must not trap Tab.
        hidden = ctk.CTkFrame(root)
        controls.CTkButton(hidden, text="Hidden").pack()
        check = controls.CTkCheckBox(root, text="Option")
        for widget in (first, disabled, check):
            widget.pack()
        root.update()
        self.tk.Misc.focus_force(first)
        root.update()
        first._canvas.event_generate("<Leave>")
        root.update()
        size = first.winfo_geometry()
        choice = controls.CTkOptionMenu(root, values=["Deutsch", "English"])
        choice.pack()
        following = controls.CTkButton(root, text="Next")
        following.pack()
        root.update()
        self.assertIs(choice.tk_focusNext(), following)
        self.assertIs(following.tk_focusPrev(), choice)
        self.assertEqual(check.cget("corner_radius"), 2)
        self.assertEqual(check.cget("checkbox_width"), 24)
        self.assertEqual(check.cget("checkbox_height"), 24)
        self.assertIs(first.tk_focusNext(), check)
        self.assertIs(check.tk_focusPrev(), first)
        self.assertFalse(first._canvas.itemcget("standard04", "dash"))
        first.event_generate("<Tab>")
        root.update()
        self.assertIs(root.focus_get(), check)
        check.event_generate("<Shift-Tab>")
        root.update()
        self.assertIs(root.focus_get(), first)
        self.assertTrue(first._canvas.itemcget("standard04", "dash"))
        root.event_generate("<ButtonPress-1>")
        root.update()
        self.assertFalse(first._canvas.itemcget("standard04", "dash"))
        first.event_generate("<Tab>")
        root.update()
        check.event_generate("<Shift-Tab>")
        root.update()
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
        menu = controls.CTkOptionMenu(root, lines=2, height=48, width=200,
                                      values=["CPU", "GPU 0: Example graphics adapter"])
        menu.pack()
        root.update()
        for width in (240, 160, 240):
            menu.configure(width=width)
            root.update()
            face = menu._text_label
            self.assertEqual(face.winfo_pixels(face.cget("wraplength")), face.winfo_width()-6)
        self.assertFalse(errors, errors)
