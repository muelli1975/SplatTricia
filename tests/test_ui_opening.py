import unittest
from unittest.mock import patch, Mock
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw
try:
    from . import ui_opening
    from .ui_opening import evaluate, require_series, check_caption
except ImportError:
    import ui_opening
    from ui_opening import evaluate, require_series, check_caption


class OpeningTests(unittest.TestCase):
    def setUp(self):
        self.ok = Image.new('RGB', (160, 120), '#181818')
        ImageDraw.Draw(self.ok).rectangle((7, 7, 120, 21), fill='gold')
        self.box = (10, 10, 170, 130)
        self.frames = [(t, self.box, self.ok) for t in (0, .05, .2, .65)]

    def test_observer_starts_before_waiting(self):
        ticks = [1, 1, 1.05, 1.2, 1.66]
        with TemporaryDirectory() as temp, patch.object(ui_opening, 'time') as clock, \
                patch.object(ui_opening, 'capture_client', return_value=(self.box, self.ok)) as grab:
            clock.monotonic.side_effect = ticks
            def capture(*args):
                self.assertEqual(grab.call_count, clock.sleep.call_count + 1)
                return self.box, self.ok
            grab.side_effect = capture
            rows = ui_opening.watch(3, Path(temp), 'test')
            self.assertEqual(len(rows), 4)
            self.assertEqual(clock.sleep.call_count, 3)

    def test_f1_immediate(self):
        user = Mock()
        user.GetForegroundWindow.return_value = 1
        with patch.object(ui_opening.time, 'sleep') as sleep:
            handle, _, _ = ui_opening.open_help(user, 1, lambda pid: [(2, 'F1', [])], 8, ['F1'])
            self.assertEqual(handle, 2)
            self.assertEqual(user.keybd_event.call_count, 2)
            sleep.assert_not_called()

    def test_caption(self):
        for color in ('black', 'white'):
            with self.assertRaises(ValueError):
                check_caption(Image.new('RGB', (300, 14), color))
        title = Image.new('RGB', (300, 14), '#202020')
        ImageDraw.Draw(title).rectangle((12, 3, 83, 9), fill='white')
        check_caption(title)

    def test_complete(self):
        require_series(evaluate(self.frames, static=True))

    def test_missing_or_late(self):
        for frames in ([], self.frames[:2], self.frames[:3],
                       [(t, self.box, self.ok) for t in (0, .5, .65)]):
            with self.assertRaises(ValueError):
                evaluate(frames)

    def test_transient_scrollbar_even_if_first_and_last_match(self):
        changed = self.ok.copy()
        ImageDraw.Draw(changed).rectangle((150, 2, 158, 118), fill='gray')
        self.frames[1] = (.05, self.box, changed)
        with TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                evaluate(self.frames, Path(temp), static=True)
            self.assertEqual(len(list(Path(temp).glob('*.png'))), 3)

    def test_flash_incomplete_content_movement_and_resize(self):
        for box, image in [(self.box, Image.new('RGB', self.ok.size, 'white')),
                           (self.box, self.ok.transpose(Image.Transpose.FLIP_LEFT_RIGHT)),
                           ((9, 10, 169, 130), self.ok),
                           ((10, 10, 90, 70), self.ok.resize((80, 60)))]:
            self.frames[0] = (0, box, image)
            with self.assertRaises(ValueError):
                evaluate(self.frames)

    def test_persistent_empty_window(self):
        blank = Image.new('RGB', self.ok.size, '#181818')
        with self.assertRaises(ValueError):
            evaluate([(t, area, blank) for t, area, _ in self.frames])

    def test_only_caret_allowed_in_editable_window(self):
        changed = self.ok.copy()
        ImageDraw.Draw(changed).line((20, 32, 20, 51), fill='white')
        self.frames[2] = (.2, self.box, changed)
        evaluate(self.frames)
        with self.assertRaises(ValueError):
            evaluate(self.frames, static=True)

    def test_replay_rejects_bad_frame(self):
        rows = evaluate(self.frames)
        rows[1][2] = [7, 1, 21, 107]
        with self.assertRaises(ValueError):
            require_series(rows)


if __name__ == '__main__':
    unittest.main()
