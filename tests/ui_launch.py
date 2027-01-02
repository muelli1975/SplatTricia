"""Normal first start and restart, observed exclusively from a second process."""
from ui_windows import *
import ui_opening
from ui_icons import check_icon
from ui_review import box
from PIL import ImageChops
from ui_ready import sample
from ui_evidence import checked, check_speed, report, digest, assess_startup, ROUNDS
reference=json.loads(Path(__file__).with_name('ui_reference.json').read_text(encoding='utf-8'))
if reference['app'] != APP:
    raise ValueError('Wrong application reference')
# A pinned historical replay has no build record and cannot certify a new package.
if os.getenv('REVIEW_SHA') and not archive.with_name('build.json').exists():
    build=None
    print('HISTORICAL REPLAY ONLY: no build provenance',flush=True)
else:
    build=checked(archive,APP,VERSION,sha)
    report(out,build,reference,'pending')
    if build['mode'] == 'regular':
        # Verify the reviewed source inventory. Development tests live only in the checkout.
        checkout = Path(__file__).resolve().parents[1]
        snapshot = exe.parent / 'source'
        expected = set(json.loads((checkout / 'scripts/package_files.json').read_text(encoding='utf-8'))['source'])
        actual = {p.relative_to(snapshot).as_posix() for p in snapshot.rglob('*') if p.is_file()}
        if not expected or actual != expected:
            raise ValueError(f'Packaged source inventory differs: {sorted(actual ^ expected)[:8]}')
        for relative in expected:
            if (snapshot / relative).read_bytes() != (checkout / relative).read_bytes():
                raise ValueError(f'Stale packaged file: {relative}')
        subprocess.run([sys.executable, '-I', '-B', 'tests/test_ui_actions.py', 'OfflineReference', '-v'],
                       cwd=checkout, check=True, timeout=60)



def first_tab(h, bounds):
    if u.GetForegroundWindow()!=h:
        return None
    before=ImageGrab.grab(bbox=tuple(bounds))
    start=time.monotonic()
    u.keybd_event(9,0,0,0)
    time.sleep(.035)
    u.keybd_event(9,0,2,0)
    while time.monotonic()-start<1.2:
        if u.GetForegroundWindow()!=h:
            return None
        delta=ImageChops.difference(before,ImageGrab.grab(bbox=tuple(bounds)))
        if delta.getbbox():
            return round(time.monotonic()-start,3)
        time.sleep(.015)
    return None


assert not os.environ.get('UI04_TEST_EXE')
folder=exe.parent
if APP=='DiaDoris':
    folder=Path(os.environ['LOCALAPPDATA'])/'StereoTools'/APP
    folder.mkdir(exist_ok=True,parents=True)
settings=folder/'settings.json'
def observe(dpi,iteration,prefix=""):
    tag=prefix+str(dpi)+'-'+str(iteration)
    work=W.RECT()
    assert u.SystemParametersInfoW(48,0,c.byref(work),0)
    result={'target':dpi,'iteration':iteration,'desktop':info(),'work':[work.left,work.top,work.right,work.bottom],'exe_sha256':sha}
    u.SetCursorPos(4,4)
    start=time.monotonic()
    proc=subprocess.Popen([str(exe)],cwd=exe.parent)
    opening=[]
    frames=[]
    try:
        until=start+40
        loading=result['loading']=[]
        while time.monotonic()<until:
            wins=windows(proc.pid)
            if wins:
                h,title,_=wins[-1]
                b=box(h)
                stamp=time.monotonic()
                elapsed = stamp-start
                age = elapsed-opening[0][0] if opening else 0
                if age < .65 or age >= 2.5 or elapsed-opening[-1][0] >= .15:
                    opening.append((elapsed, *ui_opening.capture_client(h,out,tag)))
                if not frames:
                    result['first']=sample(h,start)
                    until=stamp+3.1
                if not loading or stamp-start-loading[-1]['at']>=.08:
                    loading.append(sample(h,start))
                if not frames or frames[-1][1:]!=[title,b]:frames.append([round(stamp-start,3),title,b])
                if age >= 2.5:
                    break
            elif frames:
                raise ValueError('startup window disappeared')
            elif proc.poll() is not None:break
            time.sleep(.012)
        result['main_opening']=ui_opening.evaluate(opening,out,tag)
        images=[(round(t,3),img) for t,_,img in opening]
        result['visible']=frames
        h,title,_=windows(proc.pid)[-1]
        result.update(monitor=monitor(h),window=u.GetDpiForWindow(h),title=title,frame=box(h),responsive=not u.IsHungAppWindow(h))
        end=images[-1][1]
        result['images']=[]
        for i,(stamp,img) in enumerate(images):
            change=ImageChops.difference(img,end).getbbox() if img.size==end.size else 'resized'
            if i==0 or i==len(images)-1 or change:
                img.save(out/(tag+'-'+str(i)+'.png'))
            result['images'].append([stamp,change])
        del images, opening
        result['settled']=sample(h,start)
        result['tab_seconds']=first_tab(h,result['frame'])
        check_icon(h, APP, dpi, 'main')
        if iteration==1 and result['tab_seconds']:
            for j in range(2):
                press(h,112)
                time.sleep(.8)
                dlgs=[w for w in windows(proc.pid) if w[0]!=h and w[1]]
                if not dlgs:break
                dh,caption,_=dlgs[0]
                check_icon(dh, APP, dpi, 'F1')
                bounds=box(dh)
                capture(tag+'-help'+str(j),bounds)
                press(dh,27)
                time.sleep(.35)
                result.setdefault('help',[]).append([caption,bounds,not u.IsWindowVisible(dh),u.GetForegroundWindow()==h])
                if u.IsWindowVisible(dh):break
        return result
    finally:
        for hw,_,_ in windows(proc.pid):u.PostMessageW(hw,16,0,0)
        try:proc.wait(4)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        result['exit']=proc.returncode
        result['saved']=settings.exists()


def run_launch_checks():
    from ui_results import validate

    order = [120,144,96]
    series = []
    identity = build or dict(app=APP, version=VERSION, platform='Windows_x64',
                             mode='historical', exe_sha256=sha)
    try:
        for name in ROUNDS:
            # Keep normal.json and its captures compatible with earlier reports.
            records = []
            series.append(records)
            path = out / ('normal.json' if name == 'initial' else f'normal-{name}.json')
            prefix = '' if name == 'initial' else name + '-'
            for dpi in order:
                scale(dpi)
                settings.unlink(missing_ok=True)
                for iteration in (0, 1):
                    try:
                        row = observe(dpi, iteration, prefix)
                    except Exception:
                        row = dict(target=dpi, iteration=iteration, failure=traceback.format_exc())
                    row.update(sequence=len(records)+1, build=build, round=name)
                    records.append(row)
                    print('OBSERVED' if name == 'initial' else 'CONTROL', row, flush=True)
                    path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
            validate(records, APP, sha, launch=True)
            for row in records:
                check_speed(row)
                if not row['loading'] or any(not x['responded'] or x['delay']>.35 for x in row['loading']):
                    raise ValueError('Unresponsive during backend initialization')
        if digest(exe) != sha or (build and checked(archive, APP, VERSION, sha) != build):
            raise ValueError('Build changed during measurement')
        assess_startup(out, series, reference, identity, 'normal', order)
    except (Exception, SystemExit):
        if build:
            report(out, build, reference, 'failed')
        raise
    finally:
        scale(96)
    if build:
        report(out, build, reference, 'passed')


if __name__ == '__main__':
    run_launch_checks()
