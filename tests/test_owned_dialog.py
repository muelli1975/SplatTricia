"""Close immediately, before CTk icon and scaling callbacks have run."""
from pathlib import Path
import sys
import tkinter as tk
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class DialogTimers(unittest.TestCase):
    def test_close_and_reopen(self):
        import customtkinter as ctk
        try:
            root = ctk.CTk()
        except tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(root.destroy)

        def cancel_fixture_timers():
            # CTk's appearance timer belongs to this isolated test interpreter.
            # Cancel it only after the dialog and sibling timer assertions.
            for timer in root.tk.splitlist(root.tk.call("after", "info")):
                root.tk.call("after", "cancel", timer)
            self.assertFalse(root.tk.splitlist(root.tk.call("after", "info")))

        self.addCleanup(cancel_fixture_timers)
        from splattricia.wiggle_dialog import WiggleDialog, WiggleOptions
        from splattricia.i18n import Translator
        root.app_dir = ROOT
        root.tr = Translator("en").tr
        root.update()
        failures = []
        root.report_callback_exception = lambda *args: failures.append(args)
        sibling = root.after(60000, lambda: None)
        for _ in range(3):
            dialog = WiggleDialog(root, WiggleOptions(), lambda *_: self.fail("unexpected save"))
            child = tk.Frame(dialog)
            pending = {widget.after(100, failures.append, "stale") for widget in (dialog, child)}
            dialog.destroy()
            timers = root.tk.splitlist(root.tk.call("after", "info"))
            self.assertTrue(pending.isdisjoint(timers))
            self.assertIn(sibling, timers)
            root.update()
        root.after_cancel(sibling)
        root.after(300, root.quit)
        root.mainloop()
        self.assertFalse(failures)


if __name__ == "__main__":
    unittest.main()
