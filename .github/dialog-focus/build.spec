import json, os, sys, marshal, importlib.util
from pathlib import Path
from PyInstaller.archive.readers import CArchiveReader
from PyInstaller.config import CONF
root=Path.cwd()
plan=json.loads((root/'.github/dialog-focus.json').read_text())
app=plan['program'];target=Path(os.environ['FOCUS_BINARY'])
archive=CArchiveReader(target); pyz=archive.open_embedded_archive('PYZ.pyz')
updated={k:compile((root/rel).read_bytes(),k.replace('.','/')+'.py','exec') for k,rel in plan['modules'].items()}
cache=root/'build/original-hooks';cache.mkdir(parents=True,exist_ok=True)
entry_scripts={k for k,item in archive.toc.items() if item[-1]=='s'}
names=list(pyz.toc)+[k for k in updated if k not in pyz.toc and k not in entry_scripts]
entries=[];code={}
for name in names:
    kind=pyz.toc[name][0] if name in pyz.toc else 0
    source='-' if kind==3 else '__init__.py' if kind==1 else 'module.py'
    entries.append((name,source,'PYMODULE'))
    if kind!=3:
        code[name]=updated[name] if name in updated else pyz.extract(name)
CONF.setdefault('code_cache',{})[id(entries)]=code
z=PYZ(entries);hooks=[]
for name,item in archive.toc.items():
    if item[-1]=='s' and name!='pyiboot01_bootstrap':
        p=cache/(name+'.pyc')
        data=marshal.dumps(updated[name]) if name in updated else archive.extract(name)
        p.write_bytes(importlib.util.MAGIC_NUMBER+b'\0'*12+data);hooks.append((name,str(p),'PYSOURCE'))
opts={}
if sys.platform=='win32':
    import pefile
    from PyInstaller.utils.win32.versioninfo import read_version_info_from_executable
    opts['icon']=str(target)
    with pefile.PE(str(target)) as pe:
        if getattr(pe,'VS_FIXEDFILEINFO',None):opts['version']=read_version_info_from_executable(str(target))
        for r in pe.DIRECTORY_ENTRY_RESOURCE.entries:
            if r.id==24:
                entry=r.directory.entries[0].directory.entries[0].data.struct
                opts['manifest']=pe.get_data(entry.OffsetToData,entry.Size).decode('utf-8-sig')
contents=next((x.split(' ',1)[1] for x in archive.options if x.startswith('pyi-contents-directory ')),'.')
flags=[(x,'','OPTION') for x in archive.options if not x.startswith('pyi-contents-directory ')]
e=EXE(z,hooks,flags,name=app,exclude_binaries=True,console=False,debug=False,strip=False,upx=False,contents_directory=contents,**opts)
coll=COLLECT(e,strip=False,upx=False,name=app)
