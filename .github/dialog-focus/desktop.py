"""Inspect native windows through ordinary keyboard and mouse input in release EXEs."""
import ctypes
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import tempfile
import hashlib
import unicodedata
import traceback
from PIL import Image, ImageGrab, ImageDraw
import psutil
import numpy as np
from rapidocr_onnxruntime import RapidOCR

BASE=Path(__file__).resolve().parent
OUT=Path('captures').resolve(); OUT.mkdir(exist_ok=True)
user=ctypes.WinDLL('user32');user.SetProcessDPIAware()
user.GetForegroundWindow.restype=W.HWND
user.GetWindow.argtypes=[W.HWND,W.UINT];user.GetWindow.restype=W.HWND
user.SendMessageW.argtypes=[W.HWND,W.UINT,W.WPARAM,W.LPARAM];user.SendMessageW.restype=ctypes.c_ssize_t
user.GetClassLongPtrW.argtypes=[W.HWND,ctypes.c_int];user.GetClassLongPtrW.restype=ctypes.c_size_t
ocr=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1)
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if c.isascii() and (c.isalnum() or c==' ')).strip()
def key(code):
    user.keybd_event(code,0,0,0);user.keybd_event(code,0,2,0)
def xyclick(x,y):
    user.SetCursorPos(int(x),int(y));time.sleep(.12)
    user.mouse_event(2,0,0,0,0);user.mouse_event(4,0,0,0,0);time.sleep(.35)
def geometry(w):
    r=W.RECT()
    if ctypes.windll.dwmapi.DwmGetWindowAttribute(W.HWND(w),9,ctypes.byref(r),ctypes.sizeof(r)):
        user.GetWindowRect(W.HWND(w),ctypes.byref(r))
    return r.left,r.top,r.right,r.bottom
def title(w):
    t=ctypes.create_unicode_buffer(512);user.GetWindowTextW(W.HWND(w),t,512);return t.value
def winclass(w):
    t=ctypes.create_unicode_buffer(128);user.GetClassNameW(W.HWND(w),t,128);return t.value
def windows(pid):
    try:pids={pid}|{p.pid for p in psutil.Process(pid).children(recursive=True)}
    except psutil.NoSuchProcess:pids={pid}
    found=[]
    @ctypes.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)
    def visit(w,l):
        p=W.DWORD();user.GetWindowThreadProcessId(w,ctypes.byref(p))
        if p.value in pids and user.IsWindowVisible(w) and title(w) and winclass(w) in ('TkTopLevel','#32770'):
            found.append(w)
        return True
    user.EnumWindows(visit,0);return found
def waitlook(f,seconds):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        v=f()
        if v:return v
        time.sleep(.15)
def scans(w):
    x,y,r,b=geometry(w)
    im=ImageGrab.grab((x,y,r,b)).convert('RGB')
    data,_=ocr(np.asarray(im))
    rows=[]
    for box,label,score in (data or []):
        left,right=min(v[0] for v in box),max(v[0] for v in box)
        top,bottom=min(v[1] for v in box),max(v[1] for v in box)
        rows.append((norm(label),x+left,y+top,right-left,bottom-top,label))
    return rows
def position(rows,labels,last=False):
    for query in labels:
        q=norm(query)
        exact=[a for a in rows if a[0]==q]
        options=exact or [a for a in rows if re.search(r'(?<![a-z0-9])'+re.escape(q)+r'(?![a-z0-9])',a[0])]
        if options:
            a=options[-1 if last else 0];frac=(a[0].find(q)+len(q)/2)/max(1,len(a[0]))
            return a[1]+a[3]*frac,a[2]+a[4]/2
def snap(w,stem,slot,rows):
    if slot=='main':return
    user.SetForegroundWindow(W.HWND(w));user.SetCursorPos(geometry(w)[0]+10,geometry(w)[1]+43);time.sleep(.45)
    frame=lambda:ImageGrab.grab(geometry(w)).convert('RGB')
    image=frame()
    prefix=OUT/(stem+'_'+slot)
    image.save(str(prefix)+'.png')
    import cv2
    def rectangles(img):
        a=np.asarray(img)
        mask=np.all(a==[24,24,24],axis=2).astype('uint8')
        _,_,stats,_=cv2.connectedComponentsWithStats(mask,8)
        return sorted([(int(x),int(y),int(ww),int(h)) for x,y,ww,h,pixels in stats[1:]
                       if 50<=ww<=max(360,a.shape[1]-3) and 20<=h<=52 and y>a.shape[0]*.39 and pixels>ww*h*.32],key=lambda b:(b[1],b[0]))
    rects=rectangles(image)
    assert rects,(slot,'no button',image.size)
    bottom=rects[-1][1]
    rects=[rect for rect in rects if abs(rect[1]-bottom)<=4]
    border_rows={}
    for rect in rects:
        x,y,width,height=rect
        data=np.asarray(image)
        found=[]
        for yy in range(max(y-3,0),y+3):
            strip=data[yy,x+4:x+width-4]
            if any(np.all(strip==rgb,axis=1).mean()>.8 for rgb in ([51,51,51],[198,169,94])):found.append(yy)
        assert found,(slot,rect,'no border in resting image')
        border_rows[rect]=found[0]
    def ring(pic, rect):
        x,y,width,height=rect
        data=np.asarray(pic)
        # The detected rectangle starts at the fill, one pixel inside the clam border.
        # Measure the actual outer edge independently of the original hover fill.
        edge = data[border_rows[rect], x+3:x+width-3]
        matches = lambda rgb: np.all(edge == rgb, axis=1).mean() > .8
        assert matches([51,51,51]) or matches([198,169,94]), (slot,rect,'unknown edge',edge[len(edge)//2])
        return matches([198,169,94])
    def focus_index(pic):
        active=[i for i,r in enumerate(rects) if ring(pic,r)]
        assert len(active)<=1,('two focus borders',rects,active)
        return active[0] if active else None
    def check_edges(pic, focused, hovered=None):
        data = np.asarray(pic)
        for i, rect in enumerate(rects):
            x, y, width, height = rect
            top = border_rows[rect]
            inset = y-top
            left, right, bottom = x-inset, x+width-1+inset, y+height-1+inset
            def check_ring(offset, rgb):
                sides=(data[top+offset,left+6:right-5], data[bottom-offset,left+6:right-5],
                       data[top+5:bottom-4,left+offset], data[top+5:bottom-4,right-offset])
                assert all(np.all(side==rgb,axis=1).mean()>.95 for side in sides), (slot,i,focused,hovered,offset,rgb)
            check_ring(0,[198,169,94] if i==focused else [156,124,56] if i==hovered else [51,51,51])
            if i==hovered:
                check_ring(1,[156,124,56])
    def verify_surface(pic,rect,fill):
        x,y,width,height=rect
        data=np.asarray(pic)[y+4:y+height-4,x+4:x+width-4]
        assert np.all(data==fill,axis=2).mean()>.40,(stem,slot,rect,'wrong button fill',fill)
        assert np.all(data==[242,242,242],axis=2).any(),(stem,slot,rect,'light lettering missing')
        assert not np.all(data==[198,169,94],axis=2).any(),(stem,slot,rect,'gold inside button')
    enabled={i for i,(x,y,ww,hh) in enumerate(rects)
             if np.all(np.asarray(image)[y+4:y+hh-4,x+4:x+ww-4]==[242,242,242],axis=2).any()}
    assert enabled,(slot,'no enabled actions')
    # Tab moves rather than fabricating a window state.
    visited=set()
    for attempt in range(110):
        pic=frame();idx=focus_index(pic)
        if idx is not None and idx not in visited:
            visited.add(idx);pic.save(str(prefix)+'_Tastatur'+str(idx)+'.png')
            verify_surface(pic,rects[idx],[24,24,24])
            for other in enabled:
                x,y,width,height=rects[other]
                origin=geometry(w);user.SetCursorPos(origin[0]+x+width//2,origin[1]+y+height//2)
                time.sleep(.16);hover=frame()
                check_edges(hover,idx,other)
                verify_surface(hover,rects[other],[40,40,40])
                if other!=idx:verify_surface(hover,rects[idx],[24,24,24])
                assert geometry(w)==origin
                hover.save(str(prefix)+'_Fokus'+str(idx)+'_Maus'+str(other)+'.png')
            user.SetCursorPos(geometry(w)[0]+10,geometry(w)[1]+43);time.sleep(.12)
            check_edges(frame(),idx)
        if visited==enabled:break
        key(9);time.sleep(.05)
    assert visited==enabled,(stem,slot,'keyboard coverage',visited,enabled)
    if slot in ('Vorabladen','Preseteditor','Ausgabeverfahren','Preset') and not (slot=='Vorabladen' and stem.startswith('Scalerina')):
        assert len(rects)-1 in visited,(stem,slot,'primary button not exercised')
    if slot in ('Download','Modellhinweis') and len(rects)==2:
        assert len(visited)==2,(stem,slot,'actions not reachable')
        for x,y,width,height in rects:
            interior=np.asarray(image)[y+4:y+height-4,x+3:x+width-3]
            assert np.all(interior==[242,242,242],axis=2).any(),('text in download action not light grey',stem,slot)
            assert not np.all(interior==[198,169,94],axis=2).any(),('gold lettering in download action',stem,slot)
    rows.append(dict(slot=slot,title=title(w),buttons=rects,focus_indices=sorted(visited),geometry=geometry(w)))
    print('VERIFIED',stem,slot,rects,sorted(visited),flush=True)

def run(repo,tag,parts):
    lang=os.environ.get('DIALOG_LANG','en')
    stem=repo+'-'+tag+'-'+lang
    records=[];notes=[]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp=Path(tmp);pkg=Path('extracted').resolve()/repo
        proof=json.loads(Path('proof.json').read_text())
        if repo=='SplatTricia' and not Path('runtime-tested').exists():
            plan=json.loads(Path('.github/dialog-focus.json').read_bytes())
            for name,expected in plan['assets'].items():
                if '_Runtime_' not in name:continue
                archive=tmp/name
                subprocess.run(['gh','release','download',tag,'--repo','muelli1975/'+repo,'-p',name,'-D',tmp],check=True)
                with archive.open('rb') as f:assert 'sha256:'+hashlib.file_digest(f,'sha256').hexdigest()==expected
                subprocess.run(['7z','x','-aos','-y','-bso0','-o'+str(pkg.parent),archive],check=True)
                archive.unlink()
            Path('runtime-tested').touch()
        with (pkg/(repo+'.exe')).open('rb') as exe:
            assert hashlib.file_digest(exe,'sha256').hexdigest()==proof['exe']
        photo=tmp/'sample.png';Image.new('RGB',(480,320),'#819cb0').save(photo)
        settings={'language':lang,'schema_version':2}
        if repo in ('DepthTricia','SplatTricia','Wigglinde'):
            settings.update(last_input_file=str(photo if repo!='Wigglinde' else tmp/'nicht-vorhanden.png'),save_wiggle=True)
        if repo=='Dreamhild':
            settings['last']={'model':'AlbedoBase XL · 3.1 Large','prompt':'Ein Bergsee im Morgenlicht.','negative':''}
        if repo=='RestoRenate':settings.update(compute='cpu',method='fibo2-edit-turbo')
        if repo=='Scalerina':
            settings.update(method='flashvsr_turbo',device='NVIDIA',output=str(tmp))
        (pkg/'settings.json').write_text(json.dumps(settings),encoding='utf-8')
        if repo=='AnaChroma':
            (pkg/'presets.json').write_text('invalid QA fixture',encoding='utf-8')
        process=subprocess.Popen([str(pkg/(repo+'.exe'))],cwd=pkg)
        try:
            def find_main(): return next((w for w in windows(process.pid) if winclass(w)=='TkTopLevel' and repo.casefold() in title(w).casefold()),None)
            main=waitlook(find_main,55)
            if not main:raise RuntimeError('Kein Hauptfenster: '+repr([(winclass(w),title(w)) for w in windows(process.pid)]))
            time.sleep(1.0);user.ShowWindow(W.HWND(main),3);user.SetForegroundWindow(W.HWND(main));time.sleep(.55)
            snap(main,stem,'main',records)
            cache=None
            def scan():
                nonlocal cache
                if cache is None:
                    cache=scans(main)
                    (OUT/(stem+'_labels.json')).write_text(json.dumps(cache,ensure_ascii=False),encoding='utf-8')
                return cache
            def click(labels,last=False):
                pos=position(scan(),labels,last)
                if pos:xyclick(*pos)
                return bool(pos)
            def child():return next((w for w in windows(process.pid) if w!=main),None)
            def close(w):
                user.PostMessageW(W.HWND(w),0x10,0,0);time.sleep(.4)
                if user.IsWindowVisible(W.HWND(w)):
                    user.SetForegroundWindow(W.HWND(w));key(27);time.sleep(.3)
                user.SetForegroundWindow(W.HWND(main))
            def area(slot,labels=(),hot=None,last=False):
                if child():return
                user.SetForegroundWindow(W.HWND(main))
                if hot:key(hot)
                elif not click(labels,last):notes.append((slot,'Bedienelement nicht erkannt'));return
                w=waitlook(child,3)
                if w:
                    if winclass(w)=='TkTopLevel':snap(w,stem,slot,records)
                    else:notes.append((slot,'Systemdialog '+title(w)))
                    close(w)
                else:notes.append((slot,'kein eigenes Fenster geöffnet'))
            def file_input(labels,path):
                if child() or not click(labels):return False
                w=waitlook(child,3)
                if w and winclass(w)=='#32770':
                    user.SetForegroundWindow(W.HWND(w));time.sleep(.2)
                    import pyperclip
                    pyperclip.copy(str(path));user.keybd_event(17,0,0,0);key(86);user.keybd_event(17,0,2,0);key(13)
                    time.sleep(.8);return not child()
                if w:close(w)
                return False
            def opened(slot):
                w=waitlook(child,4)
                if w and winclass(w)=='TkTopLevel':
                    snap(w,stem,slot,records);close(w)
                else:notes.append((slot,'Dialog nicht erreicht'))
            if repo=='RestoRenate':
                assert file_input(['Bild','Image'],photo)
                cache=None
                area('Download',['Start'])
                assert any(r['slot']=='Download' and r['title'] in ('Download erforderlich','Download required') for r in records),records
            elif repo=='Dreamhild':
                area('Download',['Start'])
                assert any(r['slot']=='Download' and r['title'] in ('Download erforderlich','Download required') for r in records),records
                cache=None
                assert click(['Prompt'])
                pos=position(scans(main),['Fooocus-Stile','Fooocus styles','Fooocus'])
                assert pos,('Fooocus menu entry',scans(main))
                xyclick(*pos);win=waitlook(child,4);assert win and 'fooocus' in title(win).lower()
                labels=scans(win)
                cancel=position(labels,['Abbrechen','Cancel'])
                apply=position(labels,['Stil übernehmen','Stil ubernehmen','Apply style'])
                assert cancel and apply and cancel[0]<apply[0],labels
                snap(win,stem,'Fooocus',records);close(win)
            elif repo in ('Wigglinde','SplatTricia'):
                area('Modellhinweis' if repo=='SplatTricia' else 'Hinweis',['Start','Starten','Verarbeitung starten','Diagnose'])
            elif repo=='AnaChroma':
                opened('Presethinweis')
            elif repo=='Freeda':
                if click(['Preset speichern','Preset speicherm','Save preset']):
                    w=waitlook(child,3)
                    if w:
                        snap(w,stem,"Preseteditor",records)
                        close(w)
                        assert click(["Preset speichern","Preset speicherm","Save preset"])
                        w=waitlook(child,3); assert w
                        key(13)
                        other=waitlook(lambda:next((h for h in windows(process.pid) if h not in [w,main]),None),4)
                        if other:snap(other,stem,'Leerer_Name',records);close(other)
                        else:snap(w,stem,'Preset',records)
            elif repo=='StereoFine':
                file_input(['Links/Rechts','Left/Right'],photo)
                opened('Bildpaar_fehlt')
                assert any(r['slot']=='Bildpaar_fehlt' for r in records)
            elif repo=='DepthTricia':
                area('Download',['Start'])
                assert click(['Standard'])
                pos=position(scans(main),['Eigenes Preset anlegen','Eigenes Preset','Create custom preset'])
                assert pos;xyclick(*pos);opened('Preset')
                (tmp/'output/_temp').mkdir(parents=True,exist_ok=True)
                area('Rueckfrage',['Temporare Dateien loschen','Temporäre Dateien löschen','Delete temporary files'])
                assert (tmp/'output/_temp').is_dir()
            elif repo=='TransCora':
                area('Tonoptionen',['Tonoptionen','Audio options'])
                if click(['Voreinstellungen','Presets']):
                    pos=position(scans(main),['Speichern unter','Voreinstellung speichern','Speichern','Save as','Save preset','Save'])
                    if pos:xyclick(*pos);opened('Preset')
                    else:key(27)
            elif repo=='Scalerina':
                avi=tmp/'sample.avi'
                cmd=next(iter(pkg.rglob('ffmpeg.exe')),None) or shutil.which('ffmpeg')
                subprocess.run([str(cmd),'-hide_banner','-loglevel','error','-f','lavfi','-i','color=s=128x96:r=12','-t','1','-c:v','mpeg4','-y',str(avi)],timeout=30,check=True)
                assert file_input(['Datei','File'],avi);time.sleep(1);cache=None
                labels=scan()
                real_gpu=position(labels,['NVIDIA']) is not None
                if tag=='v1.0' or real_gpu:
                    assert click(['Start'])
                    w=waitlook(lambda:next((h for h in windows(process.pid) if title(h) in ('Download erforderlich','Download required')),None),65)
                    assert w, ('Consent unavailable',[(title(h),geometry(h)) for h in windows(process.pid)], scans(main)[-15:])
                    snap(w,stem,'Download',records);key(27);time.sleep(.6)
                else:
                    notes.append(('Start','Nur CPU verfügbar. Kein optionales GPU-Modell im Methodenmenü.'))
                cache=None
                area('Ausschnitt',['Ausschnitt wahlen','Ausschnitt wählen','Choose crop'])
                if tag=='v1.1':area('Vorabladen',['Modelle vorab laden','Preload models','Download models in advance','Pre-download models','Download models'])
            assert records,(repo,tag,notes)
            if repo=='TransCora' and lang=='en':
                assert len(records)==2 and all(r['title'] not in ('Tonoptionen','Voreinstellung speichern','Speichern unter') for r in records),records
                assert position(scan(),['Audio options']),scan()
            if repo=='Scalerina' and tag=='v1.1':
                assert {r['slot'] for r in records}>={'Ausschnitt','Vorabladen'},records

        finally:
            try:subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            except OSError:pass
            (OUT/(stem+'.json')).write_text(json.dumps(dict(records=records,notes=notes),ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':
    plan=json.loads(Path('.github/dialog-focus.json').read_text())
    run(plan['program'],'v'+plan['version'],[])
