"""Measure and change only the disposable Windows runner's primary display."""
import ctypes as c
import sys
import time
import struct
u=c.windll.user32
u.SetProcessDpiAwarenessContext(c.c_void_p(-4))

def info():
    return (u.GetSystemMetrics(0),u.GetSystemMetrics(1),u.GetDpiForSystem(),u.GetSystemMetrics(4096))

def scale(target):
    a,b=c.c_uint(),c.c_uint()
    status=u.GetDisplayConfigBufferSizes(2,c.byref(a),c.byref(b))
    if status:return ('sizes',status)
    paths=c.create_string_buffer(128*a.value)
    modes=c.create_string_buffer(128*b.value)
    status=u.QueryDisplayConfig(2,c.byref(a),paths,c.byref(b),modes,None)
    if status:return ('query',status)
    hdr=paths.raw[:12]
    buf=c.create_string_buffer(struct.pack('=iI',-3,32)+hdr,32)
    status=u.DisplayConfigGetDeviceInfo(buf)
    if status:return ('read',status)
    lo,now,hi=struct.unpack_from('=iii',buf.raw,20)
    order=[96,120,144,168,192,216,240,288,336,384,432,480]
    goal=lo+order.index(target)
    if goal>hi:return ('limit',lo,now,hi)
    arg=c.create_string_buffer(struct.pack('=iI',-4,24)+hdr+struct.pack('=i',goal),24)
    status=u.DisplayConfigSetDeviceInfo(arg)
    time.sleep(1.7)
    return ('set',lo,now,hi,goal,status)

if __name__=='__main__':
    print("Desktop",info(),flush=True)
    for dpi in (120,144,96):
        print('DPI',dpi,scale(dpi),info(),flush=True)
