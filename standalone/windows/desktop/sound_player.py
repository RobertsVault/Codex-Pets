"""Short local WAV cues; worker I/O, cancellable playback, cross-host voice gate."""
import ctypes,hashlib,logging,os,queue,threading,time,wave
from contextlib import contextmanager
from pathlib import Path

FILES={('doubao','petting'):'doubao-petting.wav',('mikan','petting'):'mikan-petting.wav',('doubao','summon'):'doubao-summon.wav',('doubao','ball'):'doubao-ball.wav',
       ('mikan','summon'):'mikan-summon.wav',('mikan','ball'):'mikan-ball.wav'}

@contextmanager
def voice_gate():
    import context
    identity=os.environ.get('LOCALAPPDATA',str(Path.home()))+context.instance_namespace()
    name='Local\\CodexPetsVoice_'+hashlib.sha256(identity.encode()).hexdigest()[:24]
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.CreateMutexW.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_wchar_p];k.CreateMutexW.restype=ctypes.c_void_p
    k.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
    k.ReleaseMutex.argtypes=[ctypes.c_void_p];k.CloseHandle.argtypes=[ctypes.c_void_p]
    h=k.CreateMutexW(None,False,name)
    acquired=bool(h) and k.WaitForSingleObject(h,0) in (0,128)
    try:yield acquired
    finally:
        if acquired:k.ReleaseMutex(h)
        if h:k.CloseHandle(h)

def playback(path):
    import winsound
    winsound.PlaySound(str(path) if path else None,winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT if path else 0)

class SoundPlayer:
    def __init__(self,folder,play=playback,gate=voice_gate,clock=time.monotonic):
        self.folder=Path(folder);self.play=play;self.gate=gate;self.clock=clock
        self.pending=queue.Queue(maxsize=1);self.cancelled=threading.Event();self.closed=False;self.last=-100
        self.thread=None;self.state='idle';self.last_error=None
    def cancel(self):
        self.cancelled.set()
        if self.state in ('queued','waiting','playing'):self.state='cancelled'
    def status(self):return {'state':self.state,'error':self.last_error}
    def request(self,pet,event,enabled):
        if not enabled:self.state='muted';return False
        if self.closed or (pet,event) not in FILES:return False
        self.last=self.clock();self.cancel();self.cancelled=threading.Event()
        self.state='queued';self.last_error=None
        try:self.pending.get_nowait()
        except queue.Empty:pass
        self.pending.put_nowait((self.folder/FILES[pet,event],self.cancelled))
        if self.thread is None:
            self.thread=threading.Thread(target=self.run,daemon=True,name='pet-audio');self.thread.start()
        return True
    def run(self):
        while not self.closed:
            try:path,cancel=self.pending.get(timeout=.2)
            except queue.Empty:continue
            if cancel.is_set():continue
            try:
                with wave.open(str(path),'rb') as wav:
                    duration=wav.getnframes()/wav.getframerate()
                    if not 0<duration<=2:raise ValueError('Unexpected audio duration')
                deadline=time.monotonic()+4
                while not cancel.is_set() and not self.closed:
                    with self.gate() as acquired:
                        if cancel.is_set():break
                        if acquired:
                            self.state='playing'
                            try:self.play(path);cancel.wait(duration)
                            finally:self.play(None)
                            if cancel is self.cancelled:self.state='cancelled' if cancel.is_set() else 'played'
                            break
                    if time.monotonic()>=deadline:
                        if cancel is self.cancelled:self.state='busy_timeout'
                        break
                    if cancel is self.cancelled:self.state='waiting'
                    cancel.wait(.02)
            except Exception as error:
                if cancel is self.cancelled:self.state='failed';self.last_error=type(error).__name__
                logging.exception('Pet audio cue unavailable')
    def close(self):
        self.closed=True;self.cancel()
        if self.thread:
            self.thread.join(.5)
            if self.thread.is_alive():raise TimeoutError('Audio worker did not stop before deadline')
