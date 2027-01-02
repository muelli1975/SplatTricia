"""Extra tests on the same extracted EXE. Restrict interaction to known safe controls."""
import ctypes as c
from ctypes import wintypes as W
import time,os
import ui_opening
from PIL import ImageGrab,ImageChops
u=c.windll.user32
def box(h):
    r=W.RECT()
    if c.windll.dwmapi.DwmGetWindowAttribute(h,9,c.byref(r),c.sizeof(r)):
        u.GetWindowRect(h,c.byref(r))
    return [r.left,r.top,r.right,r.bottom]
def check(h,result,windows,proc,out,name,press,app):
    p=result.get('probe',{})
    work=W.RECT()
    assert u.SystemParametersInfoW(48,0,c.byref(work),0)
    L,T,R,B=result['work']=[work.left,work.top,work.right,work.bottom]
    result['frame']=box(h)
    if not p.get('root'):return
    cr=W.RECT()
    u.GetClientRect(h,c.byref(cr))
    pt=W.POINT()
    u.ClientToScreen(h,c.byref(pt))
    x0,y0,w0,h0=p['root']
    sx,sy=cr.right/w0,cr.bottom/h0
    result['client']=[pt.x,pt.y,cr.right,cr.bottom]
    def rect(b):
        x,y,w,t=b
        left=pt.x+round(sx*(x-x0))
        top=pt.y+round(sy*(y-y0))
        return (left,top,left+round(sx*w),top+round(sy*t))
    def seen(b):
        x,y,r,b=rect(b)
        return x>=max(L,pt.x) and y>=max(T,pt.y) and r<=min(R,pt.x+cr.right) and b<=min(B,pt.y+cr.bottom)
    def snap(tag):
        time.sleep(.28)
        a=ImageGrab.grab()
        if tag:a.save(out/(name+'-'+tag+'.png'))
        return a
    def move(b,right=False):
        x,y,r,t=rect(b)
        u.SetCursorPos(r-max(9,round(10*sx)) if right else (x+r)//2,(y+t)//2)
        time.sleep(.13)
    def click(b,right=False,settle=True):
        if not seen(b) or u.GetForegroundWindow()!=h:return False
        move(b,right)
        u.mouse_event(2,0,0,0,0)
        time.sleep(.07)
        u.mouse_event(4,0,0,0,0)
        if settle:time.sleep(.3)
        return True
    def esc():
        u.keybd_event(27,0,0,0)
        time.sleep(.05)
        u.keybd_event(27,0,2,0)
        time.sleep(.2)
    from ui_actions import HOVER, required_dialogs
    from ui_ready import sample
    import json
    from pathlib import Path
    live = p.get('live_positions') is True
    if not live and not os.getenv('REVIEW_SHA'):
        raise AssertionError('missing current position probe')
    def positions():
        if not live:
            return dict(buttons={i[0]:[i[2],True] for i in p['buttons']},mapped=[])
        root=Path(proc.args[0]).parent
        marker=str(time.monotonic_ns())
        token=root/'ui-position.request'
        reply=root/'ui-position.json'
        reply.unlink(missing_ok=True)
        temp=token.with_suffix('.tmp')
        temp.write_text(marker,encoding='ascii')
        temp.replace(token)
        until=time.monotonic()+3
        while time.monotonic()<until:
            if reply.is_file():
                current=json.loads(reply.read_text(encoding='utf-8'))
                if current['marker']==marker:
                    return current
            time.sleep(.025)
        raise TimeoutError('no live control positions')
    def focus(hwnd):
        status=sample(hwnd,time.monotonic())
        return all(status[k] for k in ('foreground','focus','enabled','responded','active'))
    def visible_buttons():
        current=positions()['buttons']
        return [(path,label,current[path][0],disabled) for path,label,_,disabled in p['buttons']
                if path in current and not disabled and current[path][1] and seen(current[path][0])]
    def single_dialog():
        views=[w for w in windows(proc.pid) if w[0]!=h and w[1]]
        if len(views)>1:
            raise AssertionError(f'multiple dialogs: {views}')
        return views[0] if views else None
    if not focus(h):
        raise AssertionError('main window inactive before navigation')
    u.SetCursorPos(2,2)
    keys=[]
    for j in range(3):
        keys.append(press(h,9))
        if j==0:a=snap('focus')
    u.keybd_event(16,0,0,0)
    try:keys.append(press(h,9))
    finally:u.keybd_event(16,0,2,0)
    b=snap('back')
    # Compare only the application client. Desktop and taskbar changes are unrelated.
    window = (pt.x, pt.y, pt.x + cr.right, pt.y + cr.bottom)
    changed = ImageChops.difference(a.crop(window), b.crop(window)).getbbox()
    if changed:
        x1, y1, x2, y2 = changed
        changed = (x1 + pt.x, y1 + pt.y, x2 + pt.x, y2 + pt.y)
    result['nav'] = [keys, changed]
    lang=result['lang']
    target=HOVER[app][('de','en').index(lang)]
    buttons=visible_buttons()
    if app in ('StereoFine','AnaChroma','Freeda'):
        # The focused entry may have scrolled the first button out of view.
        first=next(i for i in p['buttons'] if i[1]==target)
        move(first[2])
        u.mouse_event(0x800,0,0,120*48,0)
        time.sleep(.45)
        u.SetCursorPos(2,2)
        time.sleep(.3)
        buttons=visible_buttons()
    result['outside']=[i[1] for i in p['buttons'] if not seen(i[2])]
    btn=next((i for i in buttons if i[1]==target),None)
    if not btn:
        raise AssertionError(f'no visible target for {target}')
    region=rect(btn[2])
    base=snap('base')
    if live:
        actions = ('Start', 'Abbrechen' if lang == 'de' else 'Cancel')
        current = positions()['buttons']
        bounds = []
        for label in actions:
            key, = [path for path, text, *_ in p['buttons'] if text == label]
            coords, hit = current[key]
            if not hit or not seen(coords):
                raise AssertionError(f'Action outside visible area: {label}')
            bounds.append(rect(coords))
        result['action_gap'] = _action_gap(base, *bounds, result['target'])
    move(btn[2])
    hot=snap('hot')
    location=positions()['buttons'].get(btn[0])
    result['hit']=bool(location and location[1] and rect(location[0])==region)
    u.SetCursorPos(2,2)
    cold=snap('cold')
    def delta(img):
        return ImageChops.difference(img.crop(region),base.crop(region)).getbbox()
    result['hover']=[btn[1],region,delta(hot),delta(cold)]
    result['desktop_changes']=[ImageChops.difference(base,frame).getbbox() for frame in (hot,cold)]
    for path, label, coords, disabled in buttons:
        if label not in ("F1 · Bedienhilfe", "F1 · Controls"):
            continue
        result["help_button"] = [label, rect(coords)]
        move(coords)
        snap("help-hover")
        if click(coords,settle=False):
            deadline=time.monotonic()+4
            while not (dlg:=single_dialog()):
                if time.monotonic()>deadline:
                    raise TimeoutError('no help after click')
                time.sleep(.005)
            dh,caption,_=dlg
            result['help_opening']=ui_opening.watch(dh,out,name+'-help-click',static=True)
            result["help_click"]=[caption,box(dh)]
            if not focus(dh):raise AssertionError("help not active")
            esc()
            time.sleep(.35)
            result["help_focus"]=focus(h)
            result["help_return"] = not u.IsWindowVisible(dh) and u.GetForegroundWindow()==h
        u.SetCursorPos(2,2)
        break
    def popup():
        hwnd = 0
        while True:
            hwnd = u.FindWindowExW(None, hwnd, '#32768', None)
            if not hwnd:
                return None
            pid = W.DWORD()
            u.GetWindowThreadProcessId(hwnd,c.byref(pid))
            if pid.value == proc.pid and u.IsWindowVisible(hwnd):
                return box(hwnd)

    fields=p['fields']
    if not live or {f[0] for f in fields}!=set(positions()['selectors']):
        raise AssertionError('selector inventory changed')
    result['expected_menus']=len(fields)
    result['menus']=[]
    for n,(path,*_) in enumerate(fields):
        item=positions()['selectors'][path]
        if not item['hit'] or not seen(item['rect']):
            raise AssertionError(f'unsafe coordinates for {path}')
        move(item['rect'],True)
        fresh=positions()['selectors'][path]
        if not (fresh['pointer'] and fresh['hit'] and item['rect']==fresh['rect']
                and item['enabled']==fresh['enabled'] and focus(h) and not popup()):
            raise AssertionError(f'unsafe target before click: {path}')
        u.mouse_event(2,0,0,0,0)
        time.sleep(.07)
        u.mouse_event(4,0,0,0,0)
        try:
            snap('field'+str(n))
            bounds=popup()
        finally:
            if popup():
                esc()
        after=positions()['selectors'][path]
        result['menus'].append(dict(index=n,path=path,hit=fresh['hit'],pointer=fresh['pointer'],
            bounds=rect(fresh['rect']),options=fresh['options'],shown=after['labels'],
            popup=bounds,enabled=fresh['enabled'],focus=focus(h),closed=not popup(),
            unchanged=fresh['value']==after['value']))
        if popup() or not focus(h) or bool(bounds)!=fresh['enabled']:
            raise AssertionError(f'unexpected menu state: {result["menus"][-1]}')
    result['dialogs']=[]
    result['dialog_checks']={}
    for label in required_dialogs(app,lang):
        buttons=visible_buttons()
        matches=[i for i in buttons if i[1]==label]
        if len(matches)!=1:
            raise AssertionError(f'expected one visible {label}, got {len(matches)}')
        control=matches[0]
        before=positions()['mapped']
        if not focus(h):
            raise AssertionError(f'focus missing before {label}')
        move(control[2])
        started=time.monotonic()
        u.mouse_event(2,0,0,0,0)
        time.sleep(.07)
        u.mouse_event(4,0,0,0,0)
        while not (dlg:=single_dialog()):
            if time.monotonic()-started>2:
                raise TimeoutError(f'no dialog after first click: {label}')
            time.sleep(.005)
        elapsed=time.monotonic()-started
        dh,caption,_=dlg
        series=ui_opening.watch(dh,out,name+'-dialog-'+str(len(result['dialogs'])))
        result.setdefault('dialog_openings',[]).append(series)
        bounds=box(dh)
        snap('dlg'+str(len(result['dialogs'])))
        if not single_dialog() or not focus(dh):
            raise AssertionError(f'dialog lost focus: {caption}')
        esc()
        time.sleep(.35)
        after=positions()['mapped']
        # A frame from an older replay cannot prove a single map event.
        count=len(set(after[len(before):])) if live else None
        closed=not u.IsWindowVisible(dh)
        result['dialogs'].append([label,caption,bounds,closed])
        result['dialog_checks'][label]=dict(opens=count,focus=focus(h),seconds=round(elapsed,3))
        if not closed or single_dialog():
            raise AssertionError(f'dialog still visible: {caption}')
    if u.GetForegroundWindow()==h and app in ('Freeda','AnaChroma','StereoFine') and fields:
        x,y,_,_=result['menus'][-1]['bounds']
        u.SetCursorPos(x+12,y+5)
        for j,d in enumerate([-3,-40,48]):
            u.mouse_event(0x800,0,0,d*120,0)
            snap('wheel'+str(j))
    if u.GetForegroundWindow()==h:
        u.ShowWindow(h,3)
        snap('max')
        result['max']=box(h)
        u.ShowWindow(h,9)
        time.sleep(.45)
        result['restored']=box(h)


def _action_gap(image, left, right, dpi):
    """Measure the space between Start and Cancel in the packaged window."""
    _, y, end, bottom = left
    start, top, _, base_y = right
    if y != top or bottom != base_y or start - end != round(8 * dpi / 96):
        raise AssertionError(f'Invalid action geometry: {left}, {right}')
    pixels = image.load()
    lines = 0
    for row in range(top + 2, bottom - 2):
        fill = pixels[end, row]
        if pixels[end - 1, row] == fill or pixels[start, row] == fill:
            continue
        if all(pixels[x, row] == fill for x in range(end + 1, start)):
            lines += 1
    if lines < 2:
        raise AssertionError('No visible gap between Start and Cancel')
    return dict(left=left, right=right, pixels=start - end, lines=lines)
