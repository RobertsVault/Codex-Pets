"""Physical-pixel geometry and per-monitor DPI, shared by both windows."""
import ctypes as C
from ctypes import wintypes as W

def enable_dpi():
    user=C.WinDLL('user32',use_last_error=True)
    try:
        user.SetProcessDpiAwarenessContext.argtypes=[C.c_void_p]
        if user.SetProcessDpiAwarenessContext(C.c_void_p(-4)):return
    except AttributeError:pass
    # A manifest may already have selected PMv2. Never lower that context.
    try:C.WinDLL('shcore').SetProcessDpiAwareness(2)
    except (AttributeError,OSError):user.SetProcessDPIAware()

class MonitorInfo(C.Structure):
    _fields_=[('size',W.DWORD),('monitor',W.RECT),('work',W.RECT),('flags',W.DWORD)]

def window_handle(root):
    user=C.WinDLL('user32')
    user.GetAncestor.argtypes=[W.HWND,W.UINT];user.GetAncestor.restype=W.HWND
    return user.GetAncestor(root.winfo_id(),2)

def dpi(root):
    user=C.WinDLL('user32');user.GetDpiForWindow.argtypes=[W.HWND]
    return user.GetDpiForWindow(window_handle(root)) or 96

def workarea(x,y):
    user=C.WinDLL('user32')
    user.MonitorFromPoint.argtypes=[W.POINT,W.DWORD];user.MonitorFromPoint.restype=W.HANDLE
    user.GetMonitorInfoW.argtypes=[W.HANDLE,C.POINTER(MonitorInfo)]
    info=MonitorInfo();info.size=C.sizeof(info)
    handle=user.MonitorFromPoint(W.POINT(round(x),round(y)),2)
    if not user.GetMonitorInfoW(handle,C.byref(info)):raise C.WinError()
    return info.work.left,info.work.top,info.work.right,info.work.bottom

def clamp(x,y,width,height,area):
    left,top,right,bottom=area
    return round(max(left,min(x,max(left,right-width)))),round(max(top,min(y,max(top,bottom-height))))

def place(root,x,y,width=None,height=None):
    # Win32 uses absolute virtual desktop coordinates, including negatives.
    user=C.WinDLL('user32');user.SetWindowPos.argtypes=[W.HWND,W.HWND,C.c_int,C.c_int,C.c_int,C.c_int,W.UINT]
    root.update_idletasks()
    flags=0x14 | (1 if width is None else 0)
    if not user.SetWindowPos(window_handle(root),None,round(x),round(y),round(width or 0),round(height or 0),flags):raise C.WinError()
