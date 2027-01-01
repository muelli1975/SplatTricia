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
                layout.install(path)
            self.assertEqual((path / 'settings.json').read_bytes(), b'untouched')
            (path / 'settings.json').unlink()
            layout.install(path)
            self.assertEqual((path / 'licenses/THIRD_PARTY.md').read_bytes(), b'notice')
            package = Path(temp) / 'app.zip'
            with zipfile.ZipFile(package, 'w') as archive:
                for file in path.rglob('*'):
                    if file.is_file():
                        archive.write(file, file.relative_to(temp))
            layout.verify(package)
            (path / 'README_EN.md').write_bytes(b'wrong version')
            with self.assertRaises(ValueError):
                layout.verify(path)

    def test_windows_placement_does_not_hide_unreachable_windows(self):
        if __package__:
            from .ui_results import validate
        else:
            from ui_results import validate
        import contextlib
        import io
        def launches(frame):
            return [dict(target=dpi, monitor=dpi, window=dpi, iteration=iteration,
                         frame=frame, work=[0, 0, 1920, 1008], exe_sha256='abc',
                         responsive=True, exit=0, visible=[[0.2, 'Application', frame]])
                    for dpi in (96, 120, 144) for iteration in (0, 1)]
        with contextlib.redirect_stdout(io.StringIO()) as output:
            validate(launches([161, 152, 1395, 1135]), 'Application', 'abc', launch=True)
        self.assertIn('::warning::', output.getvalue())
        for frame in ([0, 0, 1930, 800], [1930, 0, 2000, 500], [0, -80, 1200, 900]):
            with self.assertRaises(SystemExit):
                validate(launches(frame), 'Application', 'abc', launch=True)


if __name__ == '__main__':
    unittest.main()
