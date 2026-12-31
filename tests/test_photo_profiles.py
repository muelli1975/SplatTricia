"""Round-trip checks independent of model and graphics hardware."""
import tempfile
import unittest
from pathlib import Path
from splattricia.photo_profiles import Photos, PROFILES, write_photo


class TestOutputs(unittest.TestCase):
    def test_selection(self):
        defaults = Photos()
        self.assertEqual((defaults.sbs, defaults.anaglyph, defaults.cross), ('jpg95', 'jpg90', 'jpg90'))
        self.assertEqual(Photos.load({'sbs_suffix': '../outside'}), defaults)
        self.assertEqual(Photos.load({'sbs': 'bad'}), defaults)
        options = Photos(enabled=False, sbs='png16', sbs_suffix='-lr', cross='lossless')
        self.assertEqual(Photos.load(options.dump()), options)
        self.assertEqual(options.paths(Path('out'), 'img', True),
                         (Path('out/sbs/img-lr.png'), None, Path('out/cross/img_cross.webp')))

    def test_encoders(self):
        import numpy as np
        from PIL import Image, JpegImagePlugin
        from splattricia.anaglyph import make_anaglyph
        ramp = np.repeat((np.arange(4096, dtype=np.uint16) * 16).reshape(64, 64, 1), 3, axis=2)
        for gray in [True, False]:
            result = make_anaglyph(ramp, ramp, gray=gray)
            self.assertEqual(result.dtype, np.uint16)
            self.assertGreater(len(np.unique(result)), 256)
        with tempfile.TemporaryDirectory() as folder:
            for key, (_, ext) in PROFILES.items():
                target = Path(folder) / (key + ext)
                write_photo(target, ramp, key)
                with Image.open(target) as img:
                    img.load()
                    self.assertEqual(img.size, (64, 64))
                    if key.startswith('jpg'):
                        self.assertEqual(JpegImagePlugin.get_sampling(img), 0)
                    if key == 'tif16':
                        self.assertEqual(img.tag_v2[258], (16, 16, 16))
                    if key == 'png16':
                        self.assertEqual(target.read_bytes()[24:26], bytes([16, 2]))
