from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "source"

from scripts.package_guard import POLICY, clean

REQUIRED = {"LICENSE.txt", "requirements-lock.txt", "assets/splattricia.ico", "assets/ready.wav"}


def copy_file(relative: str) -> None:
    src = ROOT / relative
    if not src.is_file():
        raise FileNotFoundError(f"Source-Snapshot: Datei fehlt: {src}")
    dst = DEST / relative
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def main() -> int:
    if DEST.exists():
        shutil.rmtree(DEST)
    DEST.mkdir(parents=True)

    if not REQUIRED.issubset(POLICY["source"]):
        raise ValueError("Incomplete source list")
    for rel in POLICY["source"]:
        copy_file(clean(rel))

    print(f"Source-Snapshot erstellt: {DEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
