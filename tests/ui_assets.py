"""Use current digests of the existing release after any in-place patch builds."""
import json,os,subprocess,sys
from pathlib import Path
plan=json.loads(Path('.github/dialog-update.json').read_text('utf-8'))
repo=os.environ['GITHUB_REPOSITORY']
assert repo.lower()==plan['repository'].lower()
release=json.loads(subprocess.check_output(['gh','api',f"repos/{repo}/releases/tags/{plan['tag']}"]))
assert not release['draft'] and release['tag_name']==plan['tag']
digests={item['name']:item.get('digest') for item in release['assets']}
for name in plan['assets']:
    if name.endswith('.zip') and name in digests:
        digest=digests[name]
        assert digest and digest.startswith('sha256:') and len(digest)==71,name
        plan['assets'][name]=digest
        print('Current release SHA-256',name,digest,flush=True)
app=sys.argv[1]
if app=='Wigglinde':
    sys.path.insert(0,'tools')
    import prepare_title_bar_release as r
    r.download(plan,'Wigglinde_1.1_Windows_x64.zip',False)
elif app=='DepthTricia':
    sys.path.insert(0,'scripts')
    import prepare_title_bar_release as r
    r.extract(r.download(plan,r.SOURCE_ARCHIVE),r.PORTABLE.parent)
elif app=='SplatTricia':
    sys.path.insert(0,'scripts')
    import assemble_preview as r
    r.BASE_PACKAGES={name:digest.removeprefix('sha256:') for name,digest in plan['assets'].items() if name.endswith('.zip')}
    import shutil, zipfile
    sys.path.insert(0,str(Path.cwd()))
    from verify_release import program_version
    version = program_version()
    runtime = plan['tag'].removeprefix('v')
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
    assert ('SplatTricia '+version) in (package/'INSTALLATION.txt').read_text(encoding='utf-8')

else:
    raise ValueError(app)
