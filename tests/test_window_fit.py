import unittest

from splattricia.window_fit import fit_after_scale, fit_rect, remember_geometry


class ScaleFitTest(unittest.TestCase):
    def test_full_hd_change_clamps_only_the_height(self):
        rect, logical = fit_rect((0, 0, 1920, 1020), (22, 55), (550, 175),
                                 (820, 650), 1.5)
        self.assertEqual(rect, (550, 1, 1252, 1019))
        self.assertEqual(logical, (820, 643))

    def test_different_work_areas(self):
        for area in ((-1920, 40, 0, 1080), (32, 0, 1366, 728), (0, -1080, 1920, -60)):
            for scale in (1, 1.25, 1.5, 1.75, 2):
                for origin in ((-2000, 20), (640, 360), (2300, 900)):
                    (x, y, w, h), size = fit_rect(area, (22, 55), origin, (820, 650), scale)
                    self.assertTrue(area[0] <= x < x + w <= area[2])
                    self.assertTrue(area[1] <= y < y + h <= area[3])
                    self.assertTrue(size[0] <= 820 and size[1] <= 650)

    def test_no_reposition_if_already_inside(self):
        self.assertEqual(fit_rect((0, 0, 1920, 1040), (16, 39), (200, 30),
                                  (820, 650), 1), ((200, 30, 836, 689), (820, 650)))

    def test_leave_maximized_minimized_and_hidden_windows_alone(self):
        for state in ("zoomed", "iconic", "withdrawn"):
            window = type("Window", (), {"state": lambda self: state})()
            fit_after_scale(window, 1.5, (780, 600))

    def test_dpi_round_trip_on_offset_monitor(self):
        import ctypes
        from unittest.mock import Mock, patch

        user = Mock()
        user.GetAncestor.return_value = 1
        user.MonitorFromWindow.return_value = 2
        user.IsIconic.return_value = user.IsZoomed.return_value = False
        window = Mock(_fit_before_scale=None)
        window.state.return_value = "normal"
        window.winfo_id.return_value = 3

        def write(rect, bounds):
            rect.left, rect.top, rect.right, rect.bottom = bounds
            return True

        def scaled(scale, work, frame, size):
            x, y, w, h = size
            window._get_window_scaling.return_value = scale
            user.GetMonitorInfoW.side_effect = lambda _, p: write(p._obj.work, work)
            user.GetWindowRect.side_effect = lambda _, p: write(p._obj, (x, y, x + w, y + h))
            user.GetClientRect.side_effect = lambda _, p: write(p._obj, (0, 0, w - frame[0], h - frame[1]))
            user.SetWindowPos.reset_mock()
            with patch.object(ctypes, "WinDLL", return_value=user, create=True):
                fit_after_scale(window, scale, (780, 600))
            if not user.SetWindowPos.called:
                return size
            call = user.SetWindowPos.call_args.args
            self.assertEqual(call[-1], 0x14)  # do not change focus or stacking
            return call[2:6]

        initial = (-1360, 170, 1043, 857)
        self.assertEqual(scaled(1.25, (-1920, 0, 0, 1030), (18, 45), initial), initial)
        small = scaled(1.5, (-1920, 0, 0, 1020), (22, 55), (-1360, 171, 1252, 1028))
        self.assertEqual(small, (-1360, 1, 1252, 1019))
        restored = scaled(1, (-1920, 0, 0, 1040), (16, 39), (-1360, 1, 836, 682))
        self.assertEqual(restored, (-1360, 170, 836, 689))

        # A subsequent user move must replace the old anchor.
        remember_geometry(window, 2, (-1450, 140), (820, 650))
        moved = scaled(1.5, (-1920, 0, 0, 1020), (22, 55), (-1450, 140, 1252, 1030))
        self.assertEqual(moved, (-1450, 1, 1252, 1019))
        restored = scaled(1, (-1920, 0, 0, 1040), (16, 39), (-1450, 1, 836, 682))
        self.assertEqual(restored, (-1450, 140, 836, 689))

        # Windows may have already enlarged the client before CTk rescales it.
        doubled = scaled(1.25, (-1920, 0, 0, 1030), (18, 45), (-1450, 140, 1299, 1057))
        self.assertEqual(doubled, (-1450, 140, 1043, 857))
        # On another monitor use the new origin but keep the logical size.
        user.MonitorFromWindow.return_value = 5
        other = scaled(1, (0, 0, 1920, 1040), (16, 39), (72, 50, 1180, 922))
        self.assertEqual(other, (72, 50, 836, 689))

    def test_ignore_geometry_while_windows_and_toolkit_dpi_disagree(self):
        import ctypes
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        from splattricia.window_fit import track_normal_window

        user = Mock()
        user.GetAncestor.return_value = 1
        user.MonitorFromWindow.return_value = 2
        window = Mock(_fit_before_scale=None, _fit_pending=False)
        window.winfo_id.return_value = 3
        window._get_window_scaling.return_value = 1.0
        window.state.return_value = "normal"

        def read_outer(_, ptr):
            ptr._obj.left, ptr._obj.top = 550, 171
            return True

        def read_client(_, ptr):
            ptr._obj.right, ptr._obj.bottom = 820, 650
            return True

        user.GetWindowRect.side_effect = read_outer
        user.GetClientRect.side_effect = read_client
        with patch.object(ctypes, "WinDLL", return_value=user, create=True):
            track_normal_window(window)
        capture = window.bind.call_args.args[1]
        event = SimpleNamespace(widget=window)
        user.GetDpiForWindow.return_value = 96
        capture(event)
        self.assertEqual(window._fit_before_scale[3:], ((550, 171), (820, 650)))
        user.GetDpiForWindow.return_value = 120
        capture(event)
        window._get_window_scaling.return_value = 1.25
        window._fit_pending = True
        capture(event)
        window._fit_pending = False
        capture(SimpleNamespace(widget=object()))
        user.GetWindowRect.assert_called_once()

    def test_temporary_scale_changes_do_not_move_a_hidden_window(self):
        from unittest.mock import Mock, patch
        from splattricia.window_fit import schedule_fit

        w = Mock()
        w._get_window_scaling.return_value = 1.5
        w.state.return_value = 'iconic'
        schedule_fit(w, 1.5, (780, 600))
        self.assertTrue(w._fit_pending)
        w.after_idle.call_args.args[0]()
        self.assertFalse(w._fit_pending)
        w.minsize.assert_not_called()

        with patch('splattricia.window_fit.fit_after_scale') as apply:
            schedule_fit(w, 1.25, (780, 600))
            first = w.after_idle.call_args.args[0]
            schedule_fit(w, 1.5, (780, 600))
            first()
            apply.assert_not_called()
            w.after_idle.call_args.args[0]()
            apply.assert_called_once_with(w, 1.5, (780, 600))
            self.assertFalse(w._fit_pending)
