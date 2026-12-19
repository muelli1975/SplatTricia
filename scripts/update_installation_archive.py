"""Update only the installation guide and its bundled source in the published 1.1 ZIP."""
import copy
import json
from pathlib import Path
import zipfile

from assemble_preview import digest, installation_text


def main():
    release = json.loads(Path("release.json").read_text())
    assert release["tag_name"] == "v1.1" and not release["draft"]
    name = "SplatTricia_1.1.zip"
    sums = "SplatTricia_1.1_SHA256SUMS.txt"
    assets = {asset["name"]: asset["digest"] for asset in release["assets"]}
    orig = Path("original")
    out = Path("publish")
    out.mkdir()
    for entry in (name, sums):
        assert "sha256:" + digest(orig / entry) == assets[entry]
    old = (orig / sums).read_text().splitlines()
    listed = {line.split()[1]: line.split()[0] for line in old if line.strip()}
    assert set(listed) == {name, *(f"SplatTricia_1.1_Runtime_{i}.zip" for i in (1, 2))}
    assert all(assets[n] == "sha256:" + h for n, h in listed.items())

    text = installation_text().replace("\n", "\r\n").encode()
    replacements = {
        "SplatTricia/INSTALLATION.txt": text,
        "SplatTricia/source/scripts/assemble_preview.py": Path("scripts/assemble_preview.py").read_bytes(),
    }
    with zipfile.ZipFile(orig / name) as old_zip, zipfile.ZipFile(out / name, "w") as new_zip:
        assert set(replacements) <= set(old_zip.namelist())
        for info in old_zip.infolist():
            data = replacements[info.filename] if info.filename in replacements else old_zip.read(info)
            new_zip.writestr(copy.copy(info), data)
    with zipfile.ZipFile(orig / name) as before, zipfile.ZipFile(out / name) as after:
        assert before.namelist() == after.namelist()
        for path in after.namelist():
            assert after.read(path) == (replacements[path] if path in replacements else before.read(path)), path
    for part in text.decode().split("English"):
        assert all(f"{i}. " in part for i in range(1, 6))
        assert "sharp_2572gikvuh.pt" in part and "SplatTricia.exe" in part
    listed[name] = digest(out / name)
    (out / sums).write_text("".join(f"{h}  {n}\n" for n, h in listed.items()), encoding="ascii")
    config = dict(repository="muelli1975/SplatTricia", branch="main",
                  tag="v1.1", previous_tag='e4b27ab9c3f687ba5a04cf50944d4b3b1ed0c16c',
                  release_id=413998834, replace=[name, sums],
                  assets={n: assets[n] for n in (name, sums)})
    Path("package-update.json").write_text(json.dumps(config))


if __name__ == "__main__":
    main()
