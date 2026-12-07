"""Replace only the portable FFmpeg files and verify the split release ZIPs."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import zipfile

root = Path.cwd().resolve()
original, portable, publish = (root / name for name in ("original", "portable", "publish"))
plan = json.loads((root / ".github/ffmpeg-refresh-release.json").read_text(encoding="utf-8"))
exe = Path(sys.argv[1]).resolve()

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def inventory(path):
    with zipfile.ZipFile(path) as archive:
        result = {}
        for member in archive.infolist():
            name = member.filename.replace("\\", "/")
            p = PurePosixPath(name)
            if not p.parts or p.parts[0] != "SplatTricia" or ".." in p.parts or ":" in name:
                raise RuntimeError(f"Unexpected archive path: {name}")
            if not member.is_dir():
                assert name not in result, name
                result[name] = (member.CRC, member.file_size)
        return result

portable.mkdir()
publish.mkdir()
files = {}
archives = {}
for name, expected in plan["assets"].items():
    archive = original / name
    assert "sha256:" + digest(archive) == expected, name
    if archive.suffix != ".zip":
        continue
    members = inventory(archive)
    assert not files.keys() & members.keys()
    files.update(dict.fromkeys(members, name))
    archives[name] = members
    with zipfile.ZipFile(archive) as source:
        source.extractall(portable)
matches = [name for name in files if "/imageio_ffmpeg/binaries/" in name
           and PurePosixPath(name).name.startswith("ffmpeg-") and name.endswith(".exe")]
assert len(matches) == 1, matches
binary = matches[0]
target = portable / binary
assert target.is_file() and target.resolve().is_relative_to(portable)
assert "ffmpeg version 7.1-" in subprocess.check_output([target, "-version"], text=True).splitlines()[0]
shutil.copy2(exe, target)
version = subprocess.check_output([target, "-version"], text=True)
assert "ffmpeg version 9.1-" in version.splitlines()[0], version.splitlines()[0]
filters = subprocess.check_output([target, "-filters"], text=True)
assert " zscale " in filters
notes = {
    "SplatTricia/licenses/FFmpeg-build.txt": version,
    "SplatTricia/licenses/FFmpeg-source.txt": (
        "Windows FFmpeg 9.1 Essentials build, supplied by Gyan Doshi.\n"
        "Source and build information: https://github.com/GyanD/codexffmpeg/releases/tag/9.1\n"
        "FFmpeg source revision: https://github.com/FFmpeg/FFmpeg/commit/74e4393595cf2b5857f0da925c4e0dd74ea306e5\n"
        "The executable path from the previous package is retained for its existing loader.\n"
    ),
}
updates = defaultdict(list)
updates[files[binary]].append(binary)
for name, text in notes.items():
    p = portable / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    updates[files.get(name, files[binary])].append(name)
for name, replacements in updates.items():
    candidate = publish / name
    shutil.copy2(original / name, candidate)
    subprocess.run(["7z", "a", "-tzip", "-y", str(candidate), *replacements], cwd=portable, check=True)
    after = inventory(candidate)
    assert set(after) == set(archives[name]) | set(replacements)
    for member in archives[name].keys() - set(replacements):
        assert after[member] == archives[name][member], member
    with zipfile.ZipFile(candidate) as package:
        for member in replacements:
            with package.open(member) as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == digest(portable / member), member
checksum = publish / "SplatTricia_1.1_SHA256SUMS.txt"
checksum.write_text("".join(
    f"{digest(publish / name) if name in updates else plan['assets'][name].split(':', 1)[1]}  {name}\n"
    for name in sorted(archives)
), encoding="ascii", newline="\n")
print(version.splitlines()[0], "in", binary)
print("Repacked and verified:", ", ".join(sorted(updates)))
