from dataclasses import replace
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from splattricia.export_options import WiggleOptions
from splattricia.wiggle_export import export_wiggle, ExportCancelled, ffmpeg_path
from splattricia.animation_checks import check_animation


class AnimatedImageTests(unittest.TestCase):
    @staticmethod
    def view(weight):
        rgb = np.zeros((47, 65, 3), dtype=np.uint8)
        rgb[..., 1] = np.arange(65, dtype=np.uint8) * 3
        rgb[:, round(weight * 50):round(weight * 50) + 10, 0] = 255
        return rgb

    def test_cycle_count_defaults_validation_and_saved_settings(self):
        old = WiggleOptions.from_settings(dict(video_height=2160, gif_fps=25))
        self.assertEqual(old.video_cycles, 5)
        option = replace(old, video_cycles=1)
        self.assertEqual(WiggleOptions.from_settings(option.to_settings()), option)
        for invalid in (0, -1, 1.5, True, "5"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                replace(old, video_cycles=invalid).validate()

    def test_mp4_cycle_count_without_repeated_rendering(self):
        for cycles in (1, 2, 5):
            with self.subTest(cycles=cycles), tempfile.TemporaryDirectory() as temp:
                root = Path(temp); output = root / 'animation.mp4'
                options = WiggleOptions(cycle_seconds=.5, video_cycles=cycles)
                calls = []
                def render(weight):
                    calls.append(weight)
                    return self.view(weight)
                export_wiggle(render, (65, 47), options, output, root / '_temp')
                result = subprocess.run([ffmpeg_path(), '-v', 'error', '-i', str(output),
                                         '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                        check=True, capture_output=True)
                self.assertEqual(len(result.stdout), 66 * 48 * 3 * options.frame_count * cycles)
                self.assertEqual(len(calls), options.frame_count // 2 + 1)
                frame_bytes = 66 * 48 * 3
                cycle_bytes = options.frame_count * frame_bytes
                for index in range(1, cycles):
                    self.assertEqual(result.stdout[:cycle_bytes], result.stdout[index*cycle_bytes:(index+1)*cycle_bytes])

    def test_new_settings_keep_old_defaults_and_remember_each_format(self):
        old = WiggleOptions.from_settings(dict(format='mp4', video_height=1080, video_fps=60))
        self.assertEqual((old.video_height, old.video_fps), (1080, 60))
        self.assertEqual(old.avif_height, 1080)
        options = replace(old, format='avif', avif_height=2160, avif_fps=60)
        self.assertEqual(WiggleOptions.from_settings(options.to_settings()), options)

    def test_height_choices_and_format_defaults(self):
        initial = WiggleOptions()
        self.assertEqual((initial.video_height, initial.avif_height, initial.png_height),
                         (1080, 1080, 1080))
        for fmt, field in [('mp4', 'video_height'), ('avif', 'avif_height'), ('png', 'png_height')]:
            for height in (720, 1080, 1440, 2160):
                with self.subTest(fmt=fmt, height=height):
                    option = replace(initial, format=fmt, **{field: height})
                    option.validate()
                    self.assertEqual(WiggleOptions.from_settings(option.to_settings()), option)
                    self.assertEqual(option.output_size(3840, 2160), (round(height * 16 / 9), height))
                    self.assertEqual(option.output_size(2400, 3200), (height * 3 // 4, height))
                    self.assertEqual(option.output_size(65, 47), (65, 47))
            for invalid in (800, 1440.0, '1440', True):
                with self.subTest(fmt=fmt, invalid=invalid), self.assertRaises(ValueError):
                    replace(initial, format=fmt, **{field: invalid}).validate()

    def test_removed_saved_format_preserves_other_preferences(self):
        saved = dict(format='webp', webp_height=2160, webp_fps=60,
                     video_height=2160, video_fps=60, gif_fps=25,
                     avif_height=720, avif_fps=60, cycle_seconds=3.0)
        original = saved.copy()
        restored = WiggleOptions.from_settings(saved)
        self.assertEqual(restored.format, 'mp4')
        self.assertEqual((restored.video_height, restored.video_fps), (2160, 60))
        self.assertEqual((restored.avif_height, restored.avif_fps), (720, 60))
        self.assertEqual((restored.gif_fps, restored.cycle_seconds), (25, 3.0))
        self.assertEqual(saved, original)
        self.assertNotIn('webp_height', restored.to_settings())
        self.assertNotIn('webp_fps', restored.to_settings())
        with self.assertRaises(ValueError):
            WiggleOptions(format='webp').validate()

    def test_animation_timing_return_path_and_odd_edges(self):
        for fmt in ('avif',):
            for fps in (30, 60):
                with self.subTest(fmt=fmt, fps=fps), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    output = root / ('animation.' + fmt)
                    options = WiggleOptions(format=fmt, cycle_seconds=1, **{fmt + '_fps': fps})
                    calls = []
                    def render(weight):
                        calls.append(weight)
                        return self.view(weight)
                    export_wiggle(render, (65, 47), options, output, root / '_temp')
                    check_animation(output, (65, 47), 1000)
                    self.assertEqual(len(calls), fps // 2 + 1)
                    with Image.open(output) as image:
                        image.seek(0); image.load(); first = np.asarray(image.convert('RGB'))
                        image.seek(image.n_frames // 2); image.load(); middle = np.asarray(image.convert('RGB'))
                        self.assertGreater(np.abs(first.astype(float) - middle).mean(), 10)
                    self.assertFalse(list((root / '_temp').iterdir()))

    def test_cancel_during_image_encoding_preserves_existing_output(self):
        for fmt in ('avif',):
            with self.subTest(fmt=fmt), tempfile.TemporaryDirectory() as temp:
                root = Path(temp); output = root / ('animation.' + fmt)
                output.write_bytes(b'previous completed animation')
                cancelled = False
                def progress(value):
                    nonlocal cancelled
                    cancelled = value > 0.75
                with self.assertRaises(ExportCancelled):
                    export_wiggle(self.view, (65, 47), WiggleOptions(format=fmt), output,
                                  root / '_temp', progress=progress, cancel=lambda: cancelled)
                self.assertEqual(output.read_bytes(), b'previous completed animation')
                self.assertFalse(list((root / '_temp').iterdir()))

    def test_encoder_failure_preserves_existing_output(self):
        original = Image.Image.save
        def fail(image, target, format=None, **settings):
            if format == 'AVIF':
                Path(target).write_bytes(b'incomplete output')
                raise OSError('test encoder failure')
            return original(image, target, format=format, **settings)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); output = root / 'animation.avif'; output.write_bytes(b'previous')
            with patch.object(Image.Image, 'save', fail), self.assertRaises(OSError):
                export_wiggle(self.view, (65, 47), WiggleOptions(format='avif'), output, root / '_temp')
            self.assertEqual(output.read_bytes(), b'previous')
            self.assertFalse(list((root / '_temp').iterdir()))


if __name__ == '__main__':
    unittest.main()
