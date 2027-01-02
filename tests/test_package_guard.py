"""Offline negative controls for each platform's approved package inventory."""
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import package_guard as guard


class DeliveryTests(unittest.TestCase):
    def test_every_profile(self):
        for target in guard.POLICY['targets']:
            with self.subTest(target=target):
                allowed, required = guard.profile(target)
                self.assertTrue({'README_DE.md', 'README_EN.md', 'LICENSE.txt'} <= required)
                for name in allowed:
                    parts = Path(name).parts
                    self.assertFalse(set(parts) & {'__pycache__', '.git', '.github', 'tests', 'experiments'}, name)
                    self.assertNotIn(parts[-1], {'AGENTS.md', '.DS_Store', 'Vergleich.cmd', 'settings.json'})
                entries = [(p, 'file', None) for p in allowed]
                self.assertEqual(allowed, guard.check_entries(entries, target))
                minimal = [(p, 'file', None) for p in required]
                for bad in ['Vergleich.cmd', 'source/tests/test_app.py', '_internal/x/old.py',
                            'logs/file.txt', 'tools/old.exe', 'models/unused.onnx',
                            'licenses/nested/readme.bak', 'some/../file', 'C:/wrong', '/abs',
                            '_restore_previous/old.py', 'source/.github/workflows/test.yml']:
                    with self.assertRaises(ValueError, msg=bad):
                        guard.check_entries(minimal + [(bad, 'file', None)], target)
                with self.assertRaises(ValueError):
                    guard.check_entries(minimal[:-1], target)
                with self.assertRaises(ValueError):
                    guard.check_entries(minimal + [minimal[0]], target)
                with self.assertRaises(ValueError):
                    guard.check_entries(minimal[1:] + [(minimal[0][0], 'link', '../../outside')], target)
                with self.assertRaises(ValueError):
                    guard.check_entries(minimal[1:] + [(minimal[0][0], 'special', None)], target)

    def test_archive_and_update(self):
        target = 'Windows_x64'
        required = guard.profile(target)[1]
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            fresh, updated = work / 'Original', work / 'Aktualisiert'
            for root in (fresh, updated):
                for name in required:
                    p = root / name
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(b'current')
            guard.check_upgrade(fresh, updated, target)
            stale = updated / '_restore' / 'comparison.py'
            stale.parent.mkdir()
            stale.write_bytes(b'previous')
            with self.assertRaises(ValueError):
                guard.check_upgrade(fresh, updated, target)
            self.assertEqual(stale.read_bytes(), b'previous')
            stale.unlink()
            (updated / 'README_EN.md').write_bytes(b'old')
            with self.assertRaises(ValueError):
                guard.check_upgrade(fresh, updated, target)
            zipped = work / 'app.zip'
            with zipfile.ZipFile(zipped, 'w') as archive:
                for name in required:
                    archive.writestr(guard.APP + '/' + name, b'ok')
            guard.verify(zipped, target)
            with zipfile.ZipFile(zipped, 'a') as archive:
                archive.writestr('outside.cmd', b'bad')
            with self.assertRaises(ValueError):
                guard.verify(zipped, target)
            packed = work / 'app.tar.gz'
            with tarfile.open(packed, 'w:gz') as archive:
                for name in required | {'_internal/scripts/probe.py'}:
                    archive.addfile(tarfile.TarInfo(guard.APP + '/' + name), io.BytesIO())
            with self.assertRaises(ValueError):
                guard.verify(packed, target)


if __name__ == '__main__':
    unittest.main()
