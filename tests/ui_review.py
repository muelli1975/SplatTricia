"""Extra tests on the same extracted EXE. Restrict interaction to known safe controls."""
import ctypes as c
from ctypes import wintypes as W
import time,os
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
    def click(b,right=False):
        if not seen(b) or u.GetForegroundWindow()!=h:return False
        move(b,right)
        u.mouse_event(2,0,0,0,0)
        time.sleep(.07)
        u.mouse_event(4,0,0,0,0)
        time.sleep(.3)
        return True
    def esc():
        u.keybd_event(27,0,0,0)
        time.sleep(.05)
        u.keybd_event(27,0,2,0)
        time.sleep(.2)
    u.SetForegroundWindow(h)
    u.SetCursorPos(2,2)
    keys=[]
    for j in range(3):
        keys.append(press(h,9))
        if j==0:a=snap('focus')
    u.keybd_event(16,0,0,0)
    try:keys.append(press(h,9))
    finally:u.keybd_event(16,0,2,0)
    b=snap('back')
    result['nav']=[keys,ImageChops.difference(a,b).getbbox()]
    buttons=[i for i in p['buttons'] if not i[3] and seen(i[2])]
    result['outside']=[i[1] for i in p['buttons'] if not seen(i[2])]
    if buttons:
        btn=next((i for i in buttons if i[1]=='Start'),buttons[0])
        base=snap(None)
        move(btn[2])
        hot=snap('hot')
        u.SetCursorPos(2,2)
        cold=snap(None)
        result['hover']=[btn[1],rect(btn[2]),ImageChops.difference(base,hot).getbbox(),ImageChops.difference(cold,base).getbbox()]
    for path, label, coords, disabled in buttons:
        if label not in ("F1 · Bedienhilfe", "F1 · Controls"):
            continue
        result["help_button"] = [label, rect(coords)]
        move(coords)
        snap("help-hover")
        if click(coords):
            time.sleep(.65)
            dlgs=[j for j in windows(proc.pid) if j[0]!=h and j[1]]
            if dlgs:
                dh,caption,_=dlgs[0]
                result["help_click"]=[caption,box(dh)]
                press(dh,27)
                time.sleep(.35)
                result["help_return"] = not u.IsWindowVisible(dh) and u.GetForegroundWindow()==h
        u.SetCursorPos(2,2)
        break
    fields=[(n,i) for n,i in enumerate(p['fields']) if seen(i[-1])]
    result['menus']=[]
    for n,i in fields:
        if not click(i[-1],True):break
        cap=snap('field'+str(n))
        result['menus'].append([n,i[2],rect(i[-1])])
        esc()
        if not u.IsWindowVisible(h):return
    result['dialogs']=[]
    for i in buttons:
        label=i[1].lower().strip()
        if not any(s in label for s in ('prompt-assist','modelle vorab','pre-download','preload model','warteschlange','queue …','tonoptionen','audio options','diagnose','diagnostics')):continue
        if not click(i[2]):continue
        time.sleep(.75)
        dlgs=[j for j in windows(proc.pid) if j[0]!=h and j[1]]
        if dlgs:
            dh,caption,_=max(dlgs,key=lambda j:(j[2][2]-j[2][0])*(j[2][3]-j[2][1]))
            bounds=box(dh)
            snap('dlg'+str(len(result['dialogs'])))
            press(dh,27)
            time.sleep(.45)
            result['dialogs'].append([i[1],caption,bounds,not u.IsWindowVisible(dh)])
            if u.IsWindowVisible(dh):break
    if u.GetForegroundWindow()==h and app in ('Freeda','AnaChroma','StereoFine') and fields:
        x,y,_,_=rect(fields[-1][1][-1])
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
