from pathlib import Path
import sys,shutil,zipfile,json,os
from ui_evidence import identity, filename, describe
app,version,source=sys.argv[1:4]
mode, = sys.argv[4:] or ['probe']
build=identity(app,version,mode)
dest=Path("ui-package")
dest.mkdir(exist_ok=True)
zipname=dest/filename(build)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from portable_layout import install, verify
if source=='portable':
    base=Path('portable')/app
    for name in ['BUILD_INFO.json','build-info.json']:
        p=base/name
        if p.is_file():
            obj=json.loads(p.read_text(encoding='utf-8-sig'))
            obj.update(version=version,source_commit=os.environ['GITHUB_SHA'],test_build=True)
            p.write_text(json.dumps(obj,indent=2),encoding='utf-8')
    if (base/'source').is_dir():
        shutil.copytree(Path('src')/app.lower(),base/'source/src'/app.lower(),dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    install(base)
    with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for file in base.rglob('*'):
            if file.is_file():z.write(file,file.relative_to(base.parent))
    shutil.rmtree(base)
else:
    original,=Path().glob(source)
    shutil.copyfile(original,zipname)
verify(zipname)
manifest=describe(zipname,build)
(dest/'build.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
sha=manifest['archive_sha256']
print('BUILD_IDENTITY',json.dumps(manifest))
print('PACKAGE',zipname,zipname.stat().st_size,sha)
(dest/'SHA256SUMS.txt').write_text(f'{sha}  {zipname.name}\n',encoding='ascii')
