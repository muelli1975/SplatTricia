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
    def setUp(self):
        self.ref = dict(app='Test', seconds=[1.516]*6)
        self.build = dict(app='Test', version='1.0', platform='Windows_x64',
                          mode='regular', exe_sha256='example')
        self.order = (144, 96, 120)
        self.series = [[self.launch(name, d, i) for d in self.order for i in (0, 1)]
                       for name in qa.ROUNDS]

    def launch(self, name, dpi, iteration, t=1.5):
        state = dict(foreground=True, active=True, focus=True, enabled=True,
                     responded=True, delay=.01, ready=t+.01)
        return dict(round=name, target=dpi, iteration=iteration, exit=0,
                    exe_sha256='example', first=state, settled=state.copy(),
                    visible=[[t, 'Example', []]], tab_seconds=.09)

    def evaluate(self, protocol='normal'):
        return qa.evaluate_startup(self.series, self.ref, self.build, protocol, self.order)

    def change_times(self, values):
        for rows, value in zip(self.series, values, strict=True):
            rows[0] = self.launch(rows[0]['round'], 144, 0, value)

    def test_initial_and_slow_control_are_not_a_sustained_regression(self):
        self.change_times([7, 2.141, 9, 1.688])
        case = self.evaluate()[0]
        self.assertEqual(case['warnings'], ['initial launch', 'slow control'])
        self.assertEqual(case['median'], 2.141)
        self.assertFalse(case['blocked'])
        self.assertEqual(case['historical_hint'], 2.516)

    def test_history_is_advisory_until_a_comparable_median_is_reviewed(self):
        self.change_times([2.641, 2.641, 2.71, 2.141])
        case = self.evaluate()[0]
        self.assertIn('review historical trend', case['warnings'])
        self.assertNotIn('initial launch', case['warnings'])
        self.assertFalse(case['blocked'])
        self.ref['medians'] = {case['case']: dict(seconds=1.516, evidence='verified run')}
        self.assertTrue(self.evaluate()[0]['blocked'])
        self.assertFalse(self.evaluate('immediate')[0]['blocked'])
        self.build['mode'] = 'probe'
        self.assertFalse(self.evaluate()[0]['blocked'])

    def test_repeated_slow_passive_launch_and_bounded_exception(self):
        self.change_times([2, 5, 5.2, 5.1])
        for rows in self.series:
            for row in rows:
                del row['tab_seconds']
        case = self.evaluate('passive')[0]
        self.assertTrue(case['blocked'])
        with tempfile.TemporaryDirectory() as folder:
            with patch("builtins.print"), self.assertRaisesRegex(ValueError, 'Repeated slow'):
                qa.assess_startup(Path(folder), self.series, self.ref, self.build,
                                  'passive', self.order)
            result = json.loads((Path(folder)/'startup-passive.json').read_text())
            self.assertTrue(result['cases'][0]['blocked'])
        rule = dict(seconds=5.1, reason='', evidence='test record')
        self.ref['exceptions'] = {case['case']: rule}
        with self.assertRaises(ValueError):
            self.evaluate('passive')
        rule['reason'] = 'Required initialization'
        self.assertFalse(self.evaluate('passive')[0]['blocked'])
        self.build['version'] = '1.1'
        self.assertTrue(self.evaluate('passive')[0]['blocked'])

    def test_pinned_regular_medians_and_first_process(self):
        ref = json.loads(Path(__file__).with_name('ui_reference.json').read_text(encoding='utf-8'))
        provenance = ref['regular_timing_run']
        self.assertRegex(provenance['commit'], r'^[0-9a-f]{40}$')
        for field in ('archive_sha256', 'exe_sha256'):
            self.assertRegex(provenance[field], r'^[0-9a-f]{64}$')
        self.assertEqual(len(ref['medians']), 6)
        order = [120, 144, 96]
        for dpi in order:
            for i in (0, 1):
                key = f"SplatTricia/1.2/Windows_x64/regular/normal/{'-'.join(map(str, order))}/{dpi}/{i}"
                row = ref['medians'][key]
                self.assertEqual(len(row['samples']), 3)
                self.assertEqual(row['seconds'], sorted(row['samples'])[1])
                self.assertEqual(row['evidence'], provenance['workflow_job'])
                self.assertTrue(all(0 < t for t in row['samples']))
        self.change_times([2.641, 1.3, 1.4, 1.5])
        key = self.evaluate()[0]['case']
        self.ref['medians'] = {key: dict(seconds=1.3, evidence='checked')}
        self.ref['regular_timing_run'] = dict(first=2.141, workflow_job='checked')
        case = self.evaluate()[0]
        self.assertEqual(case['limit'], 2.3)
        self.assertEqual(case['initial_hint'], 3.53265)
        self.assertEqual(case['warnings'], [])
        self.ref['regular_timing_run']['first'] = 1.2
        self.assertEqual(self.evaluate()[0]['warnings'], ['initial launch'])

    def test_invalid_or_mixed_samples_cannot_pass(self):
        for value in (0, -1, True, float('nan'), float('inf')):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.change_times([1, 1, value, 1])
                self.evaluate()
        self.change_times([1, 1, 1, 1])
        for key, value in [('target', 96), ('iteration', 1), ('exit', 1),
                           ('exe_sha256', 'other'), ('round', 'initial'), ('failure', 'hung')]:
            with patch.dict(self.series[1][0], {key:value}), self.assertRaises(ValueError):
                self.evaluate()
        self.series.pop()
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_no_median_for_usability_failures(self):
        for rows in self.series:
            row = rows[-1]
            for key in ('first','settled'):
                for field in ('foreground','active','focus','enabled','responded','delay'):
                    bad = .351 if field == 'delay' else False
                    with patch.dict(row[key], {field:bad}), self.assertRaises(ValueError):
                        self.evaluate()
            with patch.dict(row['first'], ready=2.001), self.assertRaises(ValueError):
                self.evaluate('passive')
            for bad in (None, 0, .751, float('nan')):
                with patch.dict(row, tab_seconds=bad), self.assertRaises(ValueError):
                    self.evaluate('immediate')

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
