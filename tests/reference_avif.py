"""Run just the frozen reference encoders, independent of the old UI self-test."""
import hashlib
import json
from pathlib import Path
import sys
import types

import numpy as np
from PyInstaller.archive.readers import CArchiveReader

binary, target = map(Path, sys.argv[1:])
spec = json.loads(binary.with_name("reference.json").read_text())
with binary.open("rb") as stream:
    assert hashlib.file_digest(stream, "sha256").hexdigest() == spec["exe"]
modules = CArchiveReader(str(binary)).open_embedded_archive("PYZ.pyz")
for suffix in ("", ".export_options", ".output_writer", ".animated_image",
               ".wiggle_export", ".animation_checks"):
    name = "splattricia" + suffix
    assert name not in sys.modules
    module = types.ModuleType(name)
    module.__package__ = "splattricia"
    if not suffix:
        module.__path__ = []
    sys.modules[name] = module
    exec(modules.extract(name), vars(module))
    if suffix:
        setattr(sys.modules["splattricia"], suffix[1:], module)

from splattricia import __version__
from splattricia.animation_checks import check_animation
from splattricia.wiggle_export import WiggleOptions, export_wiggle

assert __version__ == spec["version"]


def view(weight):
    rgb = np.zeros((47,64,3), dtype=np.uint8)
    rgb[...,1] = np.arange(64,dtype=np.uint8)*4
    rgb[:,round(weight*50):round(weight*50)+10,0] = 255
    return rgb


target.mkdir(exist_ok=True)
results = []
for fps in (30,60):
    path = target / f"animation-{fps}.avif"
    export_wiggle(view, (64,47), WiggleOptions(format="avif", cycle_seconds=1, avif_fps=fps),
                  path, target / "_temp")
    results.append(check_animation(path, (64,47), 1000))
(target / "report.json").write_text(json.dumps(dict(version=__version__, animated_images=results)))
