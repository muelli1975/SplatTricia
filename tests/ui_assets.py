"""Only prepare the pinned runtime in a fresh CI workspace."""
import json
import os
from pathlib import Path
import sys
APP = "SplatTricia"
TAG = "v1.1"
if sys.argv[1:] != [APP] or os.environ["GITHUB_REPOSITORY"].lower() != "muelli1975/splattricia":
    raise ValueError("Unexpected application")

sys.path.insert(0, "scripts")
import assemble_preview as r

r.BASE_PACKAGES = {
    "SplatTricia_1.1.zip": "1ae4ed781399b9727b56d620b04cc50564e7f25aef2d893eb10df0d6b1963137",
    "SplatTricia_1.1_Runtime_1.zip": "f683d9fd1a6d08339004073e84d19e09cd90c9ee97d2c71162b4cf29df30cc35",
    "SplatTricia_1.1_Runtime_2.zip": "7cfa03d01433706345b95d9c04b819ea29381c2a0123a0b61f0b005cbfacb9be"
}
import shutil, zipfile
sys.path.insert(0,str(Path.cwd()))
from verify_release import program_version
version = program_version()
runtime = TAG.removeprefix('v')
assert os.environ['GITHUB_REF_NAME'] == 'development/'+version
package = r.assemble(Path('base'),Path('portable'),stable=False,
                     application_version=version, runtime_version=runtime)
base = Path('reference')
base.mkdir()
original = base/'SplatTricia.exe'
shutil.copyfile(package/'SplatTricia.exe',original)
locales = base/'reference-locales'
locales.mkdir()
for name in r.BASE_PACKAGES:
    with zipfile.ZipFile(Path('base')/name) as z:
        for entry in z.namelist():
            if entry.replace(chr(92),'/').startswith('SplatTricia/_internal/splattricia/locales/') and entry.endswith('.json'):
                (locales/Path(entry).name).write_bytes(z.read(entry))
assert {p.name for p in locales.glob('*.json')} >= {'de.json','en.json'}
meta = dict(version=runtime,exe=r.digest(original),assets=r.BASE_PACKAGES)
(base/'reference.json').write_text(json.dumps(meta))
print('RUNTIME',json.dumps(meta))
assert ('SplatTricia '+version) in (package/'README_DE.md').read_text(encoding='utf-8')
