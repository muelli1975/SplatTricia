"""Update only the manual model notice in the published 1.0 package set."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path.cwd()
BASE = ROOT / 'base'
APP = ROOT / 'portable/SplatTricia'
OUT = ROOT / 'candidates'
STEM = 'SplatTricia_1.0'
MANIFEST = STEM + '_manifest.json'
SUMS = STEM + '_SHA256SUMS.txt'
ASSETS = json.loads((ROOT / '.github/scripts/approved-assets.json').read_text())['1.0']
SOURCES = ['src/splattricia/gui.py', 'src/splattricia/app_dialogs.py',
           'src/splattricia/locales/de.json', 'src/splattricia/locales/en.json']


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def prepare():
    for name, expected in ASSETS.items():
        assert digest(BASE/name) == expected
        if name.endswith('.zip'):
            with ZipFile(BASE/name) as archive:
                archive.extractall(APP.parent)
    for name in SOURCES:
        shutil.copyfile(ROOT/name, APP/'source'/name)
    for lang in ('de', 'en'):
        shutil.copyfile(ROOT/f'src/splattricia/locales/{lang}.json', APP/f'_internal/splattricia/locales/{lang}.json')


def package():
    OUT.mkdir()
    manifest = json.loads((BASE/MANIFEST).read_bytes())
    changed = {'SplatTricia/SplatTricia.exe': APP/'SplatTricia.exe'}
    changed.update({'SplatTricia/source/'+name: APP/'source'/name for name in SOURCES})
    for lang in ('de','en'):
        name = f'_internal/splattricia/locales/{lang}.json'
        changed['SplatTricia/'+name] = APP/name
    original_files = dict(manifest['files'])
    changed = {key: path for key, path in changed.items()
               if original_files.get(key) != digest(path)}
    # All three members were already added or modified by the published manual
    # notice. Its baseline-relative count therefore stays the same on this update.
    assert set(changed) <= {'SplatTricia/SplatTricia.exe',
                            'SplatTricia/source/src/splattricia/gui.py',
                            'SplatTricia/source/src/splattricia/app_dialogs.py'}
    assert set(changed) <= original_files.keys()
    replaced = []
    for item in manifest['packages']:
        name = item['name']
        old, new = BASE/name, OUT/name
        with ZipFile(old) as z:
            members = {n.replace(chr(92),'/'): n for n in z.namelist()}
        edits = {key:path for key,path in changed.items() if key in members or
                 (name == STEM+'.zip' and key not in original_files)}
        if not edits:
            continue
        shutil.copyfile(old,new)
        # 7-Zip copies compressed records for every unmodified member.
        subprocess.run(['7z','u','-tzip',str(new),*edits],cwd=APP.parent,check=True)
        with ZipFile(new) as z:
            updated = {n.replace(chr(92),'/'):n for n in z.namelist()}
            assert len(updated) == len(z.namelist())
            assert set(updated) == set(members) | set(edits)
            assert z.testzip() is None
            for key, path in edits.items():
                with z.open(updated[key]) as f:
                    assert hashlib.file_digest(f,'sha256').hexdigest() == digest(path)
                manifest['files'][key] = digest(path)
        item.update(sha256=digest(new), size=new.stat().st_size)
        assert item['size'] < 2**31
        replaced.append(name)
    (OUT/MANIFEST).write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    sums = [(a['name'],a['sha256']) for a in manifest['packages']] + [(MANIFEST,digest(OUT/MANIFEST))]
    (OUT/SUMS).write_text(''.join(f'{value}  {name}\n' for name,value in sums),encoding='ascii')
    repo = os.environ['GITHUB_REPOSITORY']
    rel = json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/releases/tags/v1.0']))
    plan = dict(id=rel['id'],assets={n:'sha256:'+v for n,v in ASSETS.items()},replace=replaced+[MANIFEST,SUMS])
    Path('release-plan.json').write_text(json.dumps(plan))


if __name__ == '__main__':
    {'prepare':prepare,'package':package}[sys.argv[1]]()
