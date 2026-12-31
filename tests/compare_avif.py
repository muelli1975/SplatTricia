"""Compare AVIF bytes except ISO BMFF creation and modification clocks."""
from pathlib import Path
import struct
from PIL import Image, ImageChops


def without_clocks(path):
    data = bytearray(Path(path).read_bytes())
    headers = []
    def visit(lo, hi):
        while lo < hi:
            size, kind = struct.unpack_from(">I4s",data,lo)
            assert 8 <= size <= hi-lo
            end = lo+size
            if kind in (b"moov",b"trak",b"mdia"):
                visit(lo+8,end)
            if kind in (b"mvhd",b"tkhd",b"mdhd"):
                version = data[lo+8]
                assert version in (0,1)
                length = 16 if version else 8
                assert lo+12+length < end
                data[lo+12:lo+12+length] = bytes(length)
                headers.append(kind)
            lo = end
    visit(0,len(data))
    assert headers == [b"mvhd",b"tkhd",b"mdhd"],headers
    return data


def compare(before, after, fps):
    assert without_clocks(before) == without_clocks(after), "AVIF payload changed"
    with Image.open(before) as a, Image.open(after) as b:
        assert a.n_frames == b.n_frames == fps
        for i in range(fps):
            a.seek(i)
            b.seek(i)
            assert a.size == b.size == (64,47)
            assert ImageChops.difference(a.convert("RGB"),b.convert("RGB")).getbbox() is None, i
            assert a.info["duration"] == b.info["duration"], i
