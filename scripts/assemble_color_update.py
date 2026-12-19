"""Reuse the exact published 1.1 runtime; update only application and source files."""
import argparse
import json
from pathlib import Path
import assemble_preview


plan = json.loads((Path(__file__).resolve().parents[1] / '.github/dialog-update.json').read_text())
assemble_preview.BASE_PACKAGES = {name: digest.removeprefix('sha256:')
                                 for name, digest in plan['assets'].items() if name.endswith('.zip')}



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['assemble', 'package'])
    args = parser.parse_args()
    if args.stage == 'assemble':
        assemble_preview.assemble(Path('base'), Path('portable'), stable=True)
    else:
        assemble_preview.package(Path('base'), Path('portable/SplatTricia'),
                                 Path('publish'), base_version='1.1')
        for index in (1, 2):
            name = f'SplatTricia_1.1_Runtime_{index}.zip'
            assert assemble_preview.digest(Path('publish') / name) == assemble_preview.BASE_PACKAGES[name]
