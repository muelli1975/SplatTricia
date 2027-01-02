"""Run extracted portable applications on a disposable interactive Windows desktop."""
import ctypes as c
from ctypes import wintypes as W
from pathlib import Path
import hashlib,json,os,subprocess,sys,time,traceback,zipfile
from ui_display import u,info,scale
from PIL import ImageGrab
APP,VERSION=sys.argv[1:3]
out=Path('ui-results').resolve()
out.mkdir(exist_ok=True)
archive,=Path('ui-package').glob('*.zip')
unpack=Path('ui-unpacked').resolve()
if not (unpack.exists() and os.environ.get("UI05_REUSE") == "1"):
    with zipfile.ZipFile(archive) as z:z.extractall(unpack)
exe,=[p for p in unpack.rglob(APP+'.exe') if '_internal' not in p.parts]
sha=hashlib.file_digest(exe.open('rb'),'sha256').hexdigest()
if os.getenv('REVIEW_SHA') and sha != os.environ['REVIEW_SHA']:
    raise SystemExit('EXE hash does not match REVIEW_SHA')
print('FROZEN',exe,sha,flush=True)
u.MonitorFromWindow.restype=W.HANDLE
def monitor(hwnd):
    x,y=W.UINT(),W.UINT()
    h=u.MonitorFromWindow(hwnd,1)
    result=c.windll.shcore.GetDpiForMonitor(W.HANDLE(h),0,c.byref(x),c.byref(y))
    return x.value if not result else -1
def windows(pid):
    found=[]
    @c.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)
    def visit(h,_):
        p=W.DWORD()
        u.GetWindowThreadProcessId(h,c.byref(p))
        if p.value==pid and u.IsWindowVisible(h):
            name=c.create_unicode_buffer(256)
            klass=c.create_unicode_buffer(128)
            u.GetWindowTextW(h,name,256)
            u.GetClassNameW(h,klass,128)
            r=W.RECT()
            u.GetWindowRect(h,c.byref(r))
            alpha=c.c_ubyte()
            flags=W.DWORD()
            hidden=u.GetLayeredWindowAttributes(h,None,c.byref(alpha),c.byref(flags)) and flags.value&2 and not alpha.value
            if not hidden and klass.value in ('TkTopLevel','#32770') and r.right>r.left and r.bottom>r.top:
                found.append((h,name.value,[r.left,r.top,r.right,r.bottom]))
        return True
    u.EnumWindows(visit,0)
    return found
def press(hwnd,key):
    time.sleep(.15)
    if u.GetForegroundWindow()!=hwnd:return False
    u.keybd_event(key,0,0,0)
    time.sleep(.06)
    u.keybd_event(key,0,2,0)
    return True
def capture(name,r):
    box=(max(0,r[0]),max(0,r[1]),min(r[2],info()[0]),min(r[3],info()[1]))
    if box[2]>box[0] and box[3]>box[1]:
        ImageGrab.grab(bbox=box).save(out/(name+'.png'))
def run(dpi,lang):
    import ui_opening
    from ui_actions import HELP
    name=f'{dpi}-{lang}'
    folder=exe.parent
    if APP=='DiaDoris':
        folder=Path(os.environ['LOCALAPPDATA'])/'StereoTools'/APP
        folder.mkdir(exist_ok=True,parents=True)
    (folder/'settings.json').write_text(json.dumps({'language':lang,'schema_version':2}),encoding='utf-8')
    path=exe.parent/'ui04.json'
    path.unlink(missing_ok=True)
    for stale in ('ui-position.request','ui-position.json'):
        (exe.parent/stale).unlink(missing_ok=True)
    result=dict(target=dpi,lang=lang,desktop=info(),exe_sha256=sha)
    proc=subprocess.Popen([str(exe)],cwd=exe.parent,env=dict(os.environ,UI04_TEST_EXE='1'))
    try:
        start=time.monotonic()
        frames=[]
        while time.monotonic()-start<38 and proc.poll() is None:
            wins=windows(proc.pid)
            if wins:
                h,title,r=wins[-1]
                if not frames or frames[-1][1:]!=[title,r]:frames.append([round(time.monotonic()-start,3),title,r])
                if len(frames)==1 and 'initial' not in result:
                    result['initial']=r
                    result['main_opening']=ui_opening.watch(h,out,name+'-probe')
                    capture(name+'-first',r)
                if path.exists() and path.stat().st_size:
                    time.sleep(.4)
                    break
            time.sleep(.025)
        result['visible']=frames
        wins=windows(proc.pid)
        if not wins:
            result['failure']='No visible application, exit='+str(proc.poll())
            return result
        h,title,r=wins[-1]
        result.update(monitor=monitor(h),window=u.GetDpiForWindow(h),title=title,rect=r)
        result['inside']=r[0]>=-9 and r[1]>=0 and r[2]<=info()[0]+9 and r[3]<=info()[1]+9
        capture(name+'-main',r)
        if path.exists():
            data=json.loads(path.read_text(encoding='utf-8'))
            result['probe']=data
        if APP.lower() in title.lower():
            press(h,9)
            capture(name+'-tab',r)
            if APP in HELP:
                dh, _, _ = ui_opening.open_help(u,h,windows,proc.pid,HELP[APP])
                result['f1_opening']=ui_opening.watch(dh,out,name+'-f1',static=True)
            else:
                press(h,112)
                time.sleep(1.35)
            dialogs=[item for item in windows(proc.pid) if item[0]!=h]
            if dialogs:
                dh,caption,box=dialogs[0]
                result['help']=[caption,box,u.GetDpiForWindow(dh)]
                capture(name+'-help',box)
                if not press(dh,27):raise AssertionError('help did not have focus')
                time.sleep(.4)
                result['escape']=not u.IsWindowVisible(dh)
            if os.getenv('REVIEW_SHA') or os.getenv('UI05_REVIEW'):
                from ui_review import check
                try:check(h,result,windows,proc,out,name,press,APP)
                except Exception:result['review_error']=traceback.format_exc()
            result['responsive']=not u.IsHungAppWindow(h)
        return result
    finally:
        for h,_,_ in windows(proc.pid):u.PostMessageW(h,16,0,0)
        try:proc.wait(3)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        result['exit']=proc.returncode
        if proc.returncode!=0:result['failure']=f'Process did not close normally: {proc.returncode}'
if __name__=='__main__':
    rows=[]
    try:
        for dpi in [96,120,144]:
            print('DISPLAY',dpi,scale(dpi),info(),monitor(0),flush=True)
            for lang in ['de','en']:
                try:row=run(dpi,lang)
                except Exception:
                    traceback.print_exc()
                    row=dict(target=dpi,lang=lang,failure=traceback.format_exc())
                rows.append(row)
                (out/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
                p=row.get('probe',{})
                print('QA',dpi,lang,row.get('monitor'),row.get('window'),str(row.get('title'))[:45],row.get('rect'),row.get('inside'),len(row.get('visible',[])),p.get('tk'),p.get('ctk'),p.get('complete'),len(p.get('fields',[])),len(p.get('moved',[])),len(p.get('problems',[])),bool(row.get('help')),row.get('escape'),row.get('responsive'),str(row.get('failure',''))[-80:],flush=True)
                print('DETAIL',dpi,lang,str(p.get('problems',[]))[:460],str(p.get('error',''))[:100],str(p.get('probe',''))[:170],flush=True)
    finally:scale(96)
    from ui_results import validate
    validate(rows, APP, sha, review=bool(os.getenv('REVIEW_SHA') or os.getenv('UI05_REVIEW')))
