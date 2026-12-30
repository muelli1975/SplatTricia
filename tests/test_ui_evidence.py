"""Negative controls for stale packages and misleadingly fast launches."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import importlib.util

spec = importlib.util.spec_from_file_location('evidence', Path(__file__).with_name('ui_evidence.py'))
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)


class EvidenceTests(unittest.TestCase):
    def test_bad_launches(self):
        state = dict(foreground=True, active=True, focus=True, enabled=True,
                     responded=True, delay=.01, ready=1.01)
        row = dict(first=state, settled=state, target=96, iteration=0,
                   visible=[[1, 'Example', []]], tab_seconds=.09)
        reference = dict(seconds=[1]*6)
        qa.check_speed(row, reference)
        for key in ('first','settled'):
            for field in ('foreground','active','focus','enabled','responded','delay'):
                bad = dict(state, **{field: .49 if field=='delay' else False})
                with self.subTest(key=key, field=field), self.assertRaises(ValueError):
                    qa.check_speed(dict(row, **{key: bad}), reference)
        for change in (dict(visible=[[2.4]]), dict(tab_seconds=None), dict(tab_seconds=1.2),
                       dict(first=dict(state,ready=1.8))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                qa.check_speed(dict(row, **change), reference)
        with self.assertRaises(ValueError):
            qa.check_speed(dict(row,visible=[[7]]), dict(seconds=[7]*6))

    @patch.dict(os.environ, GITHUB_SHA='1'*40, GITHUB_RUN_ID='29', GITHUB_RUN_ATTEMPT='1',
                GITHUB_REPOSITORY='example/Test')
    def test_changed_or_missing_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            build = qa.identity('Test', '1.3', 'regular')
            archive = folder / qa.filename(build)
            with zipfile.ZipFile(archive, 'w') as package:
                package.writestr('Test/Test.exe', b'binary')
            record = qa.describe(archive, build)
            manifest = folder/'build.json'
            binary = record['exe_sha256']
            def verify():
                return qa.checked(archive, 'Test', '1.3', binary)
            with self.assertRaises(FileNotFoundError):
                verify()
            manifest.write_text(json.dumps(record))
            self.assertEqual(verify(), record)
            for key in ('GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT', 'GITHUB_SHA', 'GITHUB_REPOSITORY'):
                with patch.dict(os.environ, {key:'other'}), self.assertRaises(ValueError):
                    verify()
            with self.assertRaises(ValueError):
                qa.checked(archive, 'Test', '1.3', '0'*64)
            with zipfile.ZipFile(archive, 'a') as package:
                package.writestr('other', b'changed')
            with self.assertRaises(ValueError):
                verify()


if __name__ == '__main__':
    unittest.main()
