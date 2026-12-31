"""Portable image choices with stable keys, independent of language and list order."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import os
from pathlib import Path
import re
import tempfile

PROFILES = {
    'jpg90': ('JPEG 90 · 4:4:4', '.jpg'),
    'jpg95': ('JPEG 95 · 4:4:4', '.jpg'),
    'png': ('PNG · 8 Bit', '.png'),
    'png16': ('PNG · 16 Bit', '.png'),
    'tif': ('TIFF · 8 Bit', '.tif'),
    'tif16': ('TIFF · 16 Bit', '.tif'),
    'avif': ('AVIF', '.avif'),
    'webp': ('WebP Standard', '.webp'),
    'lossless': ('WebP verlustfrei', '.webp'),
}
ANA = ('jpg90', 'jpg95', 'png16', 'tif16')


@dataclass(frozen=True)
class Photos:
    sbs: str = 'jpg95'
    anaglyph: str = 'jpg90'
    cross: str = 'jpg90'
    sbs_suffix: str = '_sbs'
    ana_suffix: str = '_anaglyph'
    cross_suffix: str = '_cross'
    enabled: bool = True

    def __post_init__(self):
        if self.sbs not in PROFILES or self.cross not in PROFILES or self.anaglyph not in ANA:
            raise ValueError('Format')
        if type(self.enabled) is not bool:
            raise ValueError('Option')
        for s in (self.sbs_suffix, self.ana_suffix, self.cross_suffix):
            if (not isinstance(s, str) or len(s) > 80 or s.endswith((' ', '.'))
                    or re.search(r'[<>:"/\\|?*\x00-\x1f]', s)):
                raise ValueError('Suffix')

    def precision(self, cross):
        return (self.sbs.endswith('16') or (self.enabled and self.anaglyph.endswith('16'))
                or (cross and self.cross.endswith('16')))

    @classmethod
    def load(cls, raw):
        try:
            return cls(**raw)
        except (ValueError, TypeError):
            return cls()

    def dump(self):
        return asdict(self)

    def paths(self, folder, stem, cross):
        def path(name, suffix, key):
            return folder / name / (stem + suffix + PROFILES[key][1])
        return (path('sbs', self.sbs_suffix, self.sbs),
                path('anaglyph', self.ana_suffix, self.anaglyph) if self.enabled else None,
                path('cross', self.cross_suffix, self.cross) if cross else None)


def check_paths(items, sources):
    seen = {str(p.resolve()).casefold() for p in sources}
    for item in items:
        for path in (item.sbs_path, item.anaglyph_path, item.cross_path):
            if path is not None:
                key = str(path.resolve()).casefold()
                if key in seen:
                    raise ValueError(f'Dateikonflikt / File conflict: {path.name}')
                seen.add(key)


def eight(data):
    import numpy as np
    if data.dtype == np.uint16:
        return ((data.astype(np.uint32) + 128) // 257).astype(np.uint8)
    if data.dtype != np.uint8:
        raise TypeError('Expected unsigned 8 or 16 bit RGB')
    return data


def write_photo(path, data, key, profile=None):
    """Atomic replacement. No implicit promotion of an already quantized image."""
    from PIL import Image
    if path.suffix.lower() != PROFILES[key][1]:
        raise ValueError('Format')
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, filename = tempfile.mkstemp(dir=path.parent, prefix='.export-', suffix=path.suffix)
    os.close(fd)
    tmp = Path(filename)
    try:
        if key.endswith('16'):
            write_rgb16(tmp, data, profile)
        else:
            options = {
                'jpg90': dict(quality=90, subsampling=0),
                'jpg95': dict(quality=95, subsampling=0),
                'png': {}, 'tif': dict(compression='tiff_lzw'),
                'avif': dict(quality=60, subsampling='4:4:4', speed=6, codec='aom'),
                'webp': dict(quality=75, method=4, alpha_quality=100),
                'lossless': dict(lossless=True, method=6, exact=True),
            }[key]
            if profile:
                options['icc_profile'] = profile
            with Image.fromarray(eight(data)) as image:
                image.save(tmp, **options)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def write_rgb16(path, rgb, profile, gamma=None):
    import numpy as np
    if rgb.dtype != np.uint16 or rgb.ndim != 3 or rgb.shape[2] not in (3, 4):
        raise ValueError('RGB/RGBA 16 Bit erwartet.')
    if path.suffix.lower() in ('.tif', '.tiff'):
        from PIL.TiffImagePlugin import ImageFileDirectory_v2
        h, w, channels = rgb.shape
        # The directory writer relocates StripOffsets to the end of the IFD.
        ifd = ImageFileDirectory_v2()
        for tag, value in ((256, w), (257, h), (258, (16,) * channels), (259, 1),
                           (262, 2), (273, 0), (277, channels), (278, h),
                           (279, rgb.nbytes), (284, 1)):
            ifd[tag] = value
        ifd.tagtype[273] = 4
        if profile:
            ifd[34675] = profile
        if channels == 4:
            ifd[338] = 2
        with path.open('wb') as file:
            ifd.save(file)
            for row in rgb:
                file.write(row.astype('<u2', copy=False).tobytes())
        return
    if path.suffix.lower() != '.png':
        raise ValueError('PNG oder TIFF erwartet.')
    # PNG scanlines use big endian samples, filter 0. Compress incrementally.
    import struct
    import zlib
    h, w, channels = rgb.shape
    with path.open('wb') as file:
        def chunk(name, data):
            file.write(struct.pack('>I', len(data)))
            file.write(name)
            file.write(data)
            file.write(struct.pack('>I', zlib.crc32(data, zlib.crc32(name))))
        file.write(b'\x89PNG\r\n\x1a\n')
        chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 16, 2 if channels == 3 else 6, 0, 0, 0))
        if gamma:
            chunk(b'gAMA', struct.pack('>I', round(gamma * 100000)))
        elif profile:
            chunk(b'iCCP', b'ICC\0\0' + zlib.compress(profile))
        encoder = zlib.compressobj(4)
        for row in rgb:
            data = encoder.compress(b'\0' + row.astype('>u2').tobytes())
            if data:
                chunk(b'IDAT', data)
        chunk(b'IDAT', encoder.flush())
        chunk(b'IEND', b'')
