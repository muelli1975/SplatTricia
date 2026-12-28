"""Normal first start and restart, observed exclusively from a second process."""
from ui_windows import *
from ui_review import box
from PIL import ImageChops
assert not os.environ.get('UI04_TEST_EXE')
folder=exe.parent
if APP=='DiaDoris':
    folder=Path(os.environ['LOCALAPPDATA'])/'StereoTools'/APP
    folder.mkdir(exist_ok=True,parents=True)
settings=folder/'settings.json'
def observe(dpi,iteration):
    tag=str(dpi)+'-'+str(iteration)
    work=W.RECT()
    assert u.SystemParametersInfoW(48,0,c.byref(work),0)
    result={'target':dpi,'iteration':iteration,'desktop':info(),'work':[work.left,work.top,work.right,work.bottom],'exe_sha256':sha}
    u.SetCursorPos(4,4)
    start=time.monotonic()
    proc=subprocess.Popen([str(exe)],cwd=exe.parent)
    images=[]
    frames=[]
    try:
        until=start+40
        while time.monotonic()<until:
            wins=windows(proc.pid)
            if wins:
                h,title,_=wins[-1]
                b=box(h)
                stamp=time.monotonic()
                if not frames:until=stamp+3.1
                if not frames or frames[-1][1:]!=[title,b]:frames.append([round(stamp-start,3),title,b])
                if len(images)<8 or stamp-start-frames[0][0]>2.5:
                    if b[2]>b[0] and b[3]>b[1]:
                        images.append((round(stamp-start,3),ImageGrab.grab(bbox=tuple(b))))
                if len(images)>=9:break
            elif proc.poll() is not None:break
            time.sleep(.025)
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
        if iteration==1:
            for j in range(2):
                press(h,112)
                time.sleep(.8)
                dlgs=[w for w in windows(proc.pid) if w[0]!=h and w[1]]
                if not dlgs:break
                dh,caption,_=dlgs[0]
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
records=[]
try:
    for dpi in [96,120,144]:
        scale(dpi)
        settings.unlink(missing_ok=True)
        for iteration in (0,1):
            try:r=observe(dpi,iteration)
            except Exception:r=dict(target=dpi,iteration=iteration,failure=traceback.format_exc())
            records.append(r)
            print('OBSERVED',r,flush=True)
            (out/'normal.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
finally:scale(96)
assert all(r.get('monitor')==r['target'] and r.get('responsive') and r.get('exit')==0 for r in records)
