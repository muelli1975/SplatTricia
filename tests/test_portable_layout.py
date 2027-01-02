"""Portable package contract, exercised without loading any application or model."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('portable_layout', ROOT / 'scripts/portable_layout.py')
layout = importlib.util.module_from_spec(spec)
spec.loader.exec_module(layout)


class PortableLayout(unittest.TestCase):
    def test_package_contract(self):
        import subprocess
        import sys
        subprocess.run([sys.executable, str(ROOT / 'tests/test_package_guard.py')], check=True)

    def test_delivery(self):
        self.assertTrue((ROOT / 'src/splattricia').is_dir())
        guides = layout.sources()
        for name, peer in zip(layout.GUIDES, reversed(layout.GUIDES)):
            guide = guides[name].read_text(encoding='utf-8')
            self.assertEqual(guide.splitlines()[0], '# SplatTricia 1.2')
            self.assertIn(f']({peer})', guide)
            self.assertIn('](LICENSE.txt)', guide)
        self.assertIn('MIT License', layout.LICENSE.read_text(encoding='utf-8-sig'))
        build = ROOT / 'build'
        build.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=build) as temp:
            path = Path(temp) / 'Prüfung mit Leerzeichen'
            path.mkdir()
            (path / 'THIRD_PARTY.md').write_bytes(b'notice')
            (path / 'settings.json').write_bytes(b'untouched')
            with self.assertRaises(ValueError):
                layout.install_guides(path)
            self.assertEqual((path / 'settings.json').read_bytes(), b'untouched')
            (path / 'settings.json').unlink()
            layout.install_guides(path)
            self.assertEqual((path / 'licenses/THIRD_PARTY.md').read_bytes(), b'notice')
            package = Path(temp) / 'app.zip'
            with zipfile.ZipFile(package, 'w') as archive:
                for file in path.rglob('*'):
                    if file.is_file():
                        archive.write(file, file.relative_to(temp))
            layout.verify_guides(package)
            (path / 'README_EN.md').write_bytes(b'wrong version')
            with self.assertRaises(ValueError):
                layout.verify_guides(path)

    def test_windows_placement_requires_complete_visible_frame(self):
        if __package__:
            from .ui_results import validate
        else:
            from ui_results import validate
        def launches(frame):
            return [dict(target=dpi, monitor=dpi, window=dpi, iteration=iteration,
                         frame=frame, work=[0, 0, 1920, 1008], exe_sha256='abc',
                         main_opening=[[t, frame, None] for t in (0, .1, .7)],
                         responsive=True, exit=0, visible=[[0.2, 'Application', frame]])
                    for dpi in (96, 120, 144) for iteration in (0, 1)]
        validate(launches([161, 25, 1395, 1008]), 'Application', 'abc', launch=True)
        for missing in (True, False):
            rows = launches([161, 25, 1395, 1008])
            if missing:
                del rows[0]['main_opening']
            else:
                rows[0]['main_opening'][1][2] = [1350, 25, 1360, 980]
            with self.assertRaises(SystemExit):
                validate(rows, 'Application', 'abc', launch=True)
        for frame in ([161, 152, 1395, 1135], [0, 0, 1920, 1009], [-1, 0, 800, 700],
                      [0, 0, 1930, 800], [1930, 0, 2000, 500], [0, -80, 1200, 900]):
            with self.assertRaises(SystemExit):
                validate(launches(frame), 'Application', 'abc', launch=True)


if __name__ == '__main__':
    unittest.main()
