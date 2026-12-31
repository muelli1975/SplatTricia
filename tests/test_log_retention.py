"""Exercise real retention in a disposable tree without opening a GUI."""
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'src'))
from splattricia.path_logic import expire_logs


class LogRetention(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / 'logs'
        self.folder.mkdir()
        self.old = self.folder / 'splattricia_error.log'
        self.content = b'traceback'
        self.now = time.time()

    def age(self, path, hours=25):
        stamp = self.now - hours * 3600
        os.utime(path, (stamp, stamp))

    def test_expire_only_own_stale_files(self):
        self.old.write_bytes(self.content)
        self.age(self.old, 23)
        expire_logs(self.folder)
        self.assertEqual(self.old.read_bytes(), self.content)
        self.age(self.old)
        keep = ['jobs.jsonl', 'application.lock', 'paused-export.json',
                'notes.log', 'project.sfin', 'latest_run.json', 'settings.json']
        for name in keep:
            path = self.folder / name
            path.write_bytes(b'preserve')
            self.age(path)
        expire_logs(self.folder)
        self.assertFalse(self.old.exists())
        for name in keep:
            self.assertEqual((self.folder / name).read_bytes(), b'preserve')

    def test_unavailable_file_is_nonfatal(self):
        self.old.write_bytes(self.content)
        self.age(self.old)
        with patch.object(Path, 'unlink', side_effect=PermissionError()):
            expire_logs(self.folder)
        self.assertEqual(self.old.read_bytes(), self.content)

    def test_symlinks_are_excluded(self):
        other = self.root / 'other'
        other.mkdir()
        target = other / self.old.name
        target.write_bytes(self.content)
        self.age(target)
        alias = self.root / 'alias'
        try:
            self.old.symlink_to(target)
            alias.symlink_to(other, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        expire_logs(self.folder)
        expire_logs(alias)
        self.assertTrue(self.old.is_symlink())
        self.assertEqual(target.read_bytes(), self.content)


if __name__ == '__main__':
    unittest.main()
