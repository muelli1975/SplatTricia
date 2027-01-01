from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"


def fail(message: str) -> None:
    raise SystemExit(f"RELEASE CHECK FAILED: {message}")


def check_python_syntax() -> None:
    for path in [ROOT / "launcher.py", ROOT / "run_splattricia.py", ROOT / "run_core.py"]:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for path in sorted((SRC / "splattricia").glob("*.py")):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def check_gui_entrypoint() -> None:
    gui_path = SRC / "splattricia" / "gui.py"
    gui_tree = ast.parse(gui_path.read_text(encoding="utf-8"), filename=str(gui_path))
    functions = {
        node.name for node in gui_tree.body if isinstance(node, ast.FunctionDef)
    }
    if "run_gui" not in functions:
        fail("GUI-Einstiegspunkt run_gui() fehlt in src/splattricia/gui.py.")

    launcher_text = (ROOT / "launcher.py").read_text(encoding="utf-8")
    for marker in [
        "from splattricia.gui import run_gui",
        "run_gui()",
    ]:
        if marker not in launcher_text:
            fail(f"GUI-Launcher verweist nicht korrekt auf run_gui(): {marker}")


def check_locales() -> None:
    de_path = SRC / "splattricia" / "locales" / "de.json"
    en_path = SRC / "splattricia" / "locales" / "en.json"
    de = json.loads(de_path.read_text(encoding="utf-8"))
    en = json.loads(en_path.read_text(encoding="utf-8"))
    if set(de) != set(en):
        fail("Sprachdateien haben unterschiedliche Schluessel.")


def program_version():
    path = SRC / "splattricia" / "__init__.py"
    values = [ast.literal_eval(node.value) for node in ast.parse(path.read_text(encoding="utf-8")).body
              if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__version__"
                                                      for t in node.targets)]
    if len(values) != 1 or not isinstance(values[0], str) or not re.fullmatch(r"[0-9]+(?:[.][0-9]+){1,2}", values[0]):
        fail("Eindeutige Programmversion fehlt.")
    return values[0]


def check_version():
    version = program_version()
    for rel in ["docs/portable/README_DE.md", "docs/portable/README_EN.md", "BUILD.md", "docs/build-checklist.md"]:
        heading = (ROOT / rel).read_text(encoding="utf-8-sig").splitlines()[0]
        if not re.search(r"SplatTricia " + re.escape(version) + r"(?:\s|$)", heading):
            fail(f"Versionsangabe {version} fehlt in der Überschrift von {rel}.")


def check_metadata_no_console() -> None:
    text = (SRC / "splattricia" / "metadata.py").read_text(encoding="utf-8")
    required = ["CREATE_NO_WINDOW", "creationflags="]
    for marker in required:
        if marker not in text:
            fail(f"Fensterloser ExifTool-Aufruf fehlt: {marker}")


def check_release_naming() -> None:
    text = (ROOT / "build_portable.bat").read_text(encoding="utf-8")
    required = [
        'verify_release.py --print-version',
        'if not defined VERSION exit /b 1',
        'set "ZIP_PATH=%CD%\\dist\\%APP_NAME%_%VERSION%.zip"',
    ]
    for marker in required:
        if marker not in text:
            fail(f"Release-Namensregel fehlt in build_portable.bat: {marker}")


def check_source_definition() -> None:
    text = (ROOT / "prepare_source_bundle.py").read_text(encoding="utf-8")
    for marker in [
        '"LICENSE.txt"',
        '"requirements-lock.txt"',
        '"assets/splattricia.ico"',
        '"assets/ready.wav"',
    ]:
        if marker not in text:
            fail(f"Source-Snapshot-Regel fehlt: {marker}")


def check_license_boundary() -> None:
    license_text = (ROOT / "LICENSE.txt").read_text(encoding="utf-8")
    if "MIT License" not in license_text or "Copyright (c) 2026 Christoph Müller" not in license_text:
        fail("LICENSE.txt ist nicht die erwartete SplatTricia-MIT-Lizenz.")
    for rel in ["docs/portable/README_DE.md", "docs/portable/README_EN.md", "SOURCE_README.md"]:
        text = (ROOT / rel).read_text(encoding="utf-8").lower()
        if "mit" not in text or "sharp" not in text:
            fail(f"Lizenztrennung ist in {rel} nicht ausreichend dokumentiert.")


def check_dist(dist: Path) -> None:
    expected = [
        dist / "SplatTricia.exe",
        dist / "README_DE.md",
        dist / "README_EN.md",
        dist / "LICENSE.txt",
        dist / "licenses" / "LICENSES.txt",
        dist / "source" / "LICENSE.txt",
        dist / "source" / "requirements-lock.txt",
        dist / "source" / "src" / "splattricia" / "gui.py",
    ]
    missing = [str(path) for path in expected if not path.is_file()]
    if missing:
        fail("Release-Dateien fehlen:\n  " + "\n  ".join(missing))
    if (dist / "models" / "sharp_2572gikvuh.pt").exists():
        fail("SHARP-Checkpoint darf nicht Bestandteil des Releases sein.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path)
    parser.add_argument("--print-version", action="store_true")
    args = parser.parse_args()
    if args.print_version:
        print(program_version())
        return 0

    check_python_syntax()
    check_gui_entrypoint()
    check_locales()
    check_version()
    check_metadata_no_console()
    check_release_naming()
    check_source_definition()
    check_license_boundary()

    if args.dist:
        check_dist(args.dist.resolve())

    print("Release-Pruefung erfolgreich.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
