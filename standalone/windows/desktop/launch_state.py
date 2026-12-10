"""Named readiness signals; a successful spawn alone is not readiness."""
import ctypes as C,os,time,uuid,json
from pathlib import Path
K=C.WinDLL('kernel32',use_last_error=True)
K.CreateEventW.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_wchar_p];K.CreateEventW.restype=C.c_void_p
K.OpenEventW.argtypes=[C.c_ulong,C.c_int,C.c_wchar_p];K.OpenEventW.restype=C.c_void_p
K.SetEvent.argtypes=[C.c_void_p];K.CloseHandle.argtypes=[C.c_void_p]
K.WaitForSingleObject.argtypes=[C.c_void_p,C.c_ulong]
def event(name):return K.CreateEventW(None,True,False,name)
def close(handle):
    if handle:K.CloseHandle(handle)
def request():
    name='Local\\CodexPetsRequest_'+uuid.uuid4().hex
    handle=event(name)
    if not handle:raise C.WinError(C.get_last_error())
    return name,handle
def signal(name):
    if not name:return
    if not name.startswith('Local\\CodexPetsRequest_') or len(name)!=len('Local\\CodexPetsRequest_')+32:raise ValueError('Invalid ready signal')
    h=K.OpenEventW(2,False,name)
    if h:K.SetEvent(h);close(h)
def ready(handle):return K.WaitForSingleObject(handle,0)==0
def runtime_name(host,pet):
    from context import instance_namespace
    return 'Local\\CodexPetsWindowReady_'+instance_namespace()+host+'_'+pet
def running_ready(host,pet,timeout=20):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        h=K.OpenEventW(0x100000,False,runtime_name(host,pet))
        if h:
            ok=ready(h);close(h)
            if ok:return True
        time.sleep(.1)
    return False
def prefs_path():return Path(os.environ.get('CODEX_PETS_LAUNCHER_DATA',str(Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'CodexPetsLauncher')))/'settings.json'
def load():
    from settings import read
    return read(prefs_path(),{'host':'codex','pet':'doubao','remember':False,'language':''})
def save(host,pet,remember):
    from settings import write
    data=load();data.update(host=host,pet=pet,remember=bool(remember))
    write(prefs_path(),data)

def language(fallback='zh'):
    return load().get('language') or fallback

def save_language(value):
    if value not in ('zh','zh-TW','en'):raise ValueError('Unsupported language')
    from settings import write
    data=load();data['language']=value
    write(prefs_path(),data)
