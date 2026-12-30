"""Check the real packaged backend, early close and CPU-only export tests."""
from ui_windows import exe, archive, APP, VERSION, out, subprocess, time, windows, u
from ui_evidence import checked, digest
from ui_ready import sample
import json

build = checked(archive,APP,VERSION,digest(exe))
assert build['mode']=='regular'
log = exe.parent/'splattricia_startup_error.log'
assert not log.exists(), log.read_text(encoding='utf-8')
for immediate in (True,False):
    start = time.monotonic()
    proc = subprocess.Popen([str(exe)],cwd=exe.parent)
    try:
        until = start + 20
        while not windows(proc.pid) and proc.poll() is None and time.monotonic()<until:
            time.sleep(.025)
        h,title,_ = windows(proc.pid)[-1]
        assert APP in title
        visible = time.monotonic()
        checks = [sample(h,start)]
        if not immediate:
            while time.monotonic()-visible<7:
                time.sleep(.05)
                checks.append(sample(h,start))
        u.PostMessageW(h,16,0,0)
        close = time.monotonic()
        assert proc.wait(12)==0
        print('BACKEND',immediate,'visible',round(visible-start,3),'close',round(time.monotonic()-close,3),
              'max_delay',max(x['delay'] for x in checks),'samples',len(checks),flush=True)
        (out/('backend-early.json' if immediate else 'backend-running.json')).write_text(json.dumps(checks))
        assert not log.exists(), log.read_text(encoding='utf-8')
        assert all(x['responded'] and x['foreground'] and x['focus'] and x['delay']<=.35 for x in checks)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()

for args in (['--smoke-test'],['--self-test',str(out/'self-test')]):
    result = subprocess.run([str(exe),*args],cwd=exe.parent,timeout=210)
    for problem in (log,out/'self-test'/'failure.txt'):
        if problem.exists():
            raise RuntimeError(problem.read_text(encoding='utf-8'))
    result.check_returncode()
report = json.loads((out/'self-test'/'report.json').read_text(encoding='utf-8'))
assert report['version']==VERSION and report['cross_view'] and len(report['gui_layouts'])==6
print('FROZEN_SELF_TEST',json.dumps(report),flush=True)
assert checked(archive,APP,VERSION,digest(exe))==build
