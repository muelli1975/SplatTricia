"""Re-use only verified runtime files. Keep separate folders for settings and exports."""
import json
from pathlib import Path
import shutil
import subprocess
import time
import os
import sys

from ui_evidence import checked, digest
from ui_windows import APP, VERSION, archive, exe, out, scale, windows, u
from ui_launch import first_tab, sample
from compare_avif import compare
from native_timeline import profile

current = checked(archive,APP,VERSION,digest(exe))
assert current['mode'] == 'regular'
base = Path('reference').resolve()
prior = base / exe.name
spec = json.loads((base/'reference.json').read_text())
assert spec['exe'] == digest(prior)
assert spec['version'] != VERSION
# These directories contain no settings. Two separate EXEs, same DLLs.
for name in ('_internal','assets','tools'):
    if (exe.parent/name).is_dir():
        shutil.copytree(exe.parent/name,base/name,copy_function=os.link,ignore=lambda path,names: {'locales'} if Path(path).name=='splattricia' else set())
old_locales = base/'_internal'/'splattricia'/'locales'
shutil.copytree(base/'reference-locales',old_locales)
(base/'models').mkdir(exist_ok=True)
assert not (base/'models'/'sharp_2572gikvuh.pt').exists()
print('BASE',spec,flush=True)
rows = []


def measure(binary,dpi,iteration):
    start = time.monotonic()
    proc = subprocess.Popen([str(binary)],cwd=binary.parent)
    created = time.monotonic()-start
    try:
        until = start+30
        while not (visible:=windows(proc.pid)):
            assert proc.poll() is None and time.monotonic()<until
            time.sleep(.015)
        h,title,rect = visible[-1]
        shown = time.monotonic()-start
        state = sample(h,start)
        tab = first_tab(h,rect)
        row = dict(version=VERSION if binary==exe else spec['version'],dpi=dpi,iteration=iteration,
                   process=round(created,3),shown=round(shown,3),title=title,first=state,tab=tab)
        rows.append(row)
        print('BENCH',json.dumps(row),flush=True)
        assert row['version'] in title and all(state[k] for k in ('foreground','active','enabled','focus','responded'))
        assert tab and 0 < tab <= .75
    finally:
        for hw,_,_ in windows(proc.pid):
            u.PostMessageW(hw,16,0,0)
        if proc.poll() is None:
            try:
                proc.wait(18)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        assert proc.returncode == 0


try:
    for index,dpi in enumerate((144,96,120)):
        scale(dpi)
        for binary in (prior,exe):
            (binary.parent/'settings.json').unlink(missing_ok=True)
        for iteration in (0,1):
            order = (prior,exe) if (index+iteration)%2==0 else (exe,prior)
            for binary in order:
                measure(binary,dpi,iteration)
finally:
    scale(96)
    (out/'benchmark.json').write_text(json.dumps(rows,indent=2))
for binary in (prior,exe):
    start=time.monotonic()
    subprocess.run([str(binary),'--smoke-test'],cwd=binary.parent,timeout=60,check=True)
    print('SYNCHRONOUS_IMPORT_AND_PROCESS',binary.name,binary.parent.name,round(time.monotonic()-start,3),flush=True)
target = out/'reference-test'
# The unchanged 1.1 self-test stops at a hardcoded dialog style before
# reaching the export. Compare its actual PYZ export modules separately.
subprocess.run([sys.executable, "-IB", str(Path(__file__).with_name("reference_avif.py").resolve()),
                str(prior), str(target.resolve())], cwd=base, timeout=210, check=True)
a,b = [json.loads((folder/'report.json').read_text()) for folder in (target,out/'self-test')]
assert a['version']==spec['version'] and b['version']==VERSION
assert a['animated_images'] == b['animated_images'], (a,b)
assert b['cross_view'] and not b['cuda_inference_tested']
for fps in (30,60):
    name = f'animation-{fps}.avif'
    compare(target/name, out/'self-test'/name, fps)
    print('MATCH_PAYLOAD_AND_PIXELS', name, digest(target/name), digest(out/'self-test'/name))
assert digest(prior)==spec['exe'] and checked(archive,APP,VERSION,digest(exe))==current

for binary in (prior,exe):
    profile(binary,windows,u)
