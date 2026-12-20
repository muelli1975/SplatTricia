from pathlib import Path
import hashlib,json,marshal,os,re,shutil,subprocess,sys,tarfile,zipfile
from PyInstaller.archive.readers import CArchiveReader,NotAnArchiveError
from fingerprint import signature
root=Path.cwd();tools=Path(__file__).resolve().parent
p=json.loads((root/'.github/dialog-focus.json').read_text());app=p['program'];name=sys.argv[1]
windows=sys.platform=='win32';mac=sys.platform=='darwin'
def run(*a,**kw):subprocess.run(list(map(str,a)),check=True,**kw)
def sha(f):
    with f.open('rb') as s:return 'sha256:'+hashlib.file_digest(s,'sha256').hexdigest()
def unpack(f,d):
    d.mkdir()
    if name.endswith('.tar.gz'):run('tar','-xzf',f,'-C',d)
    elif mac:run('ditto','-x','-k',f,d)
    else:run('7z','x','-y','-bso0','-o'+str(d),f)
def loaded(exe):
    a=CArchiveReader(exe);z=a.open_embedded_archive('PYZ.pyz')
    return {k:(z.extract(k) if k in z.toc else marshal.loads(a.extract(k))) for k in p['modules'] if k in z.toc or k in a.toc}
def check_old(k,c):
    assert signature(c) in p['baseline'].get(k,[]),('Abweichender Paketquellstand',k,signature(c))
archive=root/name;out=root/'candidate';out.mkdir()
run('gh','release','download','v'+p['version'],'-p',name,'-D',root)
assert name in p['archives'] and sha(archive)==p['assets'][name]
stage=root/'extracted';unpack(archive,stage);archive.unlink()
pkg=stage/app;assert pkg.is_dir(),list(stage.iterdir())
entry=pkg/(app+('.exe' if windows else ''))
bundle=pkg/(app+'.app')
exes=[e for e in [entry,bundle/'Contents/MacOS'/app] if e.is_file()]
expected={k:signature(compile((root/rel).read_bytes(),rel,'exec')) for k,rel in p['modules'].items()}
frozen=[]
for e in exes:
    with e.open("rb") as stream:
        if stream.read(2)==b"#!":continue
    try:scripts=loaded(e)
    except NotAnArchiveError:continue
    for k,c in scripts.items():check_old(k,c)
    assert set(scripts)==set(p['baseline']),('module inventory',set(scripts)^set(p['baseline']))
    if e.resolve() not in frozen:frozen.append(e.resolve())
if frozen:
    os.environ['FOCUS_BINARY']=str(frozen[0])
    run(sys.executable,'-m','PyInstaller','--clean','--noconfirm','--distpath',root/'frozen',tools/'build.spec')
    built=root/'frozen'/app/(app+('.exe' if windows else ''))
    assert {k:signature(c) for k,c in loaded(built).items()}==expected
    for e in frozen:shutil.copy2(built,e)
source_dirs=[pkg/'_internal',pkg,pkg/'src',bundle/'Contents/Resources',bundle/'Contents/Resources/src']
patched=set()
for k,rel in p['modules'].items():
    relmod=Path(*k.split('.')).with_suffix('.py')
    for base in source_dirs:
        dest=base/relmod
        if not dest.is_file() and not (k.endswith('dialog_buttons') and (dest.parent/'app_dialogs.py').is_file()):continue
        if dest.exists() and k in p['baseline']:
            check_old(k,compile(dest.read_bytes(),str(dest),'exec'))
        shutil.copyfile(root/rel,dest);patched.add(k)
    for sd in [pkg/'source',pkg/'Source']:
        if sd.is_dir():
            dest=sd/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/rel,dest)
if not frozen:assert patched==set(expected),('unresolved modules',set(expected)-patched)
revision=os.environ['GITHUB_SHA']
for f in [pkg/'BUILD_INFO.json',pkg/'build-info.json']:
    if f.is_file():
        data=json.loads(f.read_bytes())
        for k in ('commit','source_commit'):
            if k in data:data[k]=revision
        f.write_text(json.dumps(data,indent=2)+'\n')
for f in pkg.glob('*/SOURCE_COMMIT.txt'):f.write_text(revision+'\n')
f=pkg/'BUILD_INFO.txt'
if f.is_file():f.write_bytes(re.sub(rb'(?m)^(Commit: )[a-f0-9]{7,40}',lambda m:m[1]+revision.encode(),f.read_bytes()))
if mac and bundle.exists() and subprocess.run(['codesign','-d',str(bundle)],capture_output=True).returncode==0:
    run('codesign','--force','--sign','-',bundle);run('codesign','--verify','--deep','--strict',bundle)
f=pkg/'BUILD_HASHES.json'
if f.is_file():
    data=json.loads(f.read_bytes())
    for k in data:data[k]=sha(pkg/k).split(':')[1]
    for k,rel in p['modules'].items():
        for sd in ('source','Source'):
            if (pkg/sd/rel).is_file():data[sd+'/'+rel]=sha(pkg/sd/rel).split(':')[1]
    f.write_text(json.dumps(data,indent=2)+'\n')
if name.endswith('.tar.gz'):run('tar','-czf',out/name,'-C',stage,app)
elif mac:run('ditto','-c','-k','--sequesterRsrc','--keepParent',pkg,out/name)
else:run('7z','a','-tzip','-mx=3','-bso0',out/name,app,cwd=stage)
exe_rel=[e.relative_to(pkg) for e in frozen];shutil.rmtree(stage);unpack(out/name,stage)
for rel in exe_rel:assert {k:signature(c) for k,c in loaded(pkg/rel).items()}==expected
for k in patched:
    r=Path(*k.split('.')).with_suffix('.py')
    for base in source_dirs:
        if (base/r).is_file():assert signature(compile((base/r).read_bytes(),'module.py','exec'))==expected[k]
proof={'program':app,'version':p['version'],'package':sha(out/name).split(':')[1],'source':revision}
if windows:proof['exe']=sha(entry).split(':')[1]
(root/'proof.json').write_text(json.dumps(proof))
