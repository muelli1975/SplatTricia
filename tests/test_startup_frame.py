import importlib.util
from pathlib import Path
import unittest


class StartupFrame(unittest.TestCase):
    def test_only_the_overflow_moves(self):
        path = Path(__file__).resolve().parents[1] / 'src/splattricia/ui_standard.py'
        spec = importlib.util.spec_from_file_location('desktop_standard', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        fit = module.visible_frame
        for work, frame, expected in (
            ((0, 0, 1920, 1040), (91, 73, 891, 773), (91, 73, 891, 773)),
            ((0, 0, 1920, 1040), (91, 73, 891, 1073), (91, 40, 891, 1040)),
            ((-1600, 50, 0, 900), (-780, 10, 20, 710), (-800, 50, 0, 750)),
            ((40, 0, 1024, 768), (5, 85, 1105, 585), (40, 85, 1024, 585)),
            ((0, -900, 1600, 0), (3, -955, 1800, 20), (0, -900, 1600, 0)),
        ):
            self.assertEqual(fit(frame, work), expected)
            self.assertEqual(fit(expected, work), expected)
