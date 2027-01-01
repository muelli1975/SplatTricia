"""Run the batch controller with real cache files and simulated GPU boundaries."""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch

from PIL import Image


def controller_module():
    # Import only in this test process. No checkpoint or CUDA runtime needed.
    stubs = {
        'torch': NS(cuda=NS(get_device_name=lambda index: 'test')),
        'numpy': NS(),
        'pillow_heif': NS(register_heif_opener=lambda: None),
        'splattricia.cuda_utils': NS(require_cuda=lambda: 'test', release_cuda_cache=lambda: None),
        'splattricia.metadata': NS(copy_metadata_to_outputs=None),
        'splattricia.renderer': NS(render_ply_to_outputs=None),
        'splattricia.sharp_backend': NS(SharpSession=None),
        'splattricia.wiggle_export': NS(ExportCancelled=InterruptedError),
    }
    with patch.dict(sys.modules, stubs), patch.object(sys, 'path', sys.path.copy()):
        for name in list(sys.modules):
            if name == 'splattricia' or (name.startswith('splattricia.') and name not in stubs):
                del sys.modules[name]
        if '--package' in sys.argv:
            from PyInstaller.archive.readers import CArchiveReader
            from ui_evidence import checked, digest
            from types import ModuleType
            archive, = Path('ui-package').glob('*.zip')
            exe, = Path('ui-unpacked').rglob('SplatTricia.exe')
            import json
            version = json.loads(archive.with_name('build.json').read_text())['version']
            build = checked(archive, 'SplatTricia', version, digest(exe))
            if build['mode'] != 'regular':
                raise ValueError('Regular package required')
            print('CACHE EXE', build['exe_sha256'], flush=True)
            pyz = CArchiveReader(str(exe)).open_embedded_archive('PYZ.pyz')
            package = sys.modules['splattricia'] = ModuleType('splattricia')
            package.__path__ = []
            for key in ('cache', 'photo_profiles', 'export_options', 'config', 'models',
                        'image_input', 'naming', 'controller'):
                name = 'splattricia.' + key
                module = sys.modules[name] = ModuleType(name)
                module.__package__ = 'splattricia'
                setattr(package, key, module)
                exec(pyz.extract(name), module.__dict__)
        else:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
        from splattricia import controller
        return controller


class CacheBatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = controller_module()

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.output = self.root / 'out'
        checkpoint = self.root / 'model.pt'
        checkpoint.write_bytes(b'fixture')
        self.config = self.c.ProcessingConfig(checkpoint, copy_metadata=False)
        for name, color in [('a', 'red'), ('b', 'blue')]:
            Image.new('RGB', (8, 6), color).save(self.root / (name + '.png'))
        self.events = []
        self.failure = False
        self.session = Mock(load_seconds=0.1)
        self.session.infer_to_ply.side_effect = self.infer
        self.factory = Mock()
        self.factory.return_value.__enter__ = Mock(return_value=self.session)
        self.factory.return_value.__exit__ = Mock(return_value=False)
        self.render = Mock(return_value=NS(measured_deviation_permille=0, anaglyph_seconds=0))
        self.enterContext(patch.object(self.c, 'SharpSession', self.factory))
        self.enterContext(patch.object(self.c, 'render_ply_to_outputs', self.render))

    def infer(self, path, ply, *args):
        if self.failure and path.stem == 'a':
            raise RuntimeError('simulated inference failure')
        ply.write_bytes(b'ply-test-' + path.stem.encode())
        return NS(inference_seconds=0.1)

    def batch(self, **kwargs):
        self.events.clear()
        self.render.reset_mock()
        self.session.infer_to_ply.reset_mock()
        self.factory.reset_mock()
        return self.c.ProcessingController(self.config, self.events.append).run(
            self.root, self.output, **kwargs)

    def test_reuse_and_repair(self):
        a, b = self.batch()
        self.assertEqual(self.session.infer_to_ply.call_count, 2)
        self.assertEqual([i.status for i in self.batch()], ['ok', 'ok'])
        self.factory.assert_not_called()
        self.assertEqual(self.render.call_count, 2)
        for change in (lambda: a.ply_path.write_bytes(b'ply-test-x'),
                       lambda: a.cache_metadata_path.write_bytes(b'{'),
                       lambda: a.ply_path.unlink()):
            change()
            self.assertEqual([i.status for i in self.batch()], ['ok', 'ok'])
            self.session.infer_to_ply.assert_called_once()
            self.assertEqual(self.session.infer_to_ply.call_args.args[0], a.source_path)
            self.assertEqual(a.ply_path.read_bytes(), b'ply-test-a')
            self.assertTrue(all(i.cache_valid for i in self.batch()))
            self.factory.assert_not_called()

    def check_failure(self, force):
        a, b = self.batch()
        if not force:
            a.ply_path.write_bytes(b'ply-test-x')
        before = a.ply_path.read_bytes(), a.cache_metadata_path.read_bytes()
        self.failure = True
        items = self.batch(rebuild_ply=force)
        self.assertEqual([i.status for i in items], ['fehler_inferenz', 'ok'])
        self.assertEqual([call.kwargs['ply_path'] for call in self.render.call_args_list], [b.ply_path])
        self.assertEqual([e.item_key for e in self.events if e.stage == 'item_error'], [a.key])
        self.assertEqual(self.events[-1].details, dict(ok=1, total_count=2))
        self.assertEqual((a.ply_path.read_bytes(), a.cache_metadata_path.read_bytes()), before)
        self.failure = False
        self.assertEqual([i.status for i in self.batch()], ['ok', 'ok'])
        self.assertEqual(self.session.infer_to_ply.call_count, 0 if force else 1)

    def test_failed_explicit_rebuild_never_renders_previous_ply(self):
        self.check_failure(True)

    def test_failed_repair_never_renders_damaged_ply(self):
        self.check_failure(False)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--package'])
