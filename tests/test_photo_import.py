"""Exercise the actual photo entry point and reject accidental animation flattening."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'src')]
from splattricia.image_input import collect_images, load_work_image


class PhotoImportTests(unittest.TestCase):
    def test_still_and_animation(self):
        with TemporaryDirectory() as d:
            folder = Path(d).resolve()
            path = folder / 'test_sbs.AVIF'
            photo = Image.new('RGB', (32, 16), (40, 50, 180))
            photo.save(path, quality=60, subsampling='4:4:4')
            self.assertTrue(path in collect_images(folder, False, folder / "out"))
            result = load_work_image(path, 0)
            size = result.size if isinstance(result, Image.Image) else result.shape[1::-1]
            self.assertEqual(size, (32, 16))
            photo.save(path, save_all=True, duration=[33, 34],
                       append_images=[Image.new('RGB', photo.size, 'red')])
            with self.assertRaises((ValueError, RuntimeError)):
                load_work_image(path, 0)


if __name__ == '__main__':
    unittest.main()
