"""Authenticated user-local Windows pipe. Worker never calls Tk or loads images."""
import hashlib,json,os,queue,threading,time
from pathlib import Path
from multiprocessing.connection import Listener,PipeConnection,deliver_challenge,answer_challenge
from multiprocessing import AuthenticationError
import context

class AuthDeadline:
    def __init__(self,conn,timeout=2,stop=lambda:False):self.conn=conn;self.until=time.monotonic()+timeout;self.stop=stop
    def recv_bytes(self,maxlength=None):
        while not self.stop():
            remaining=self.until-time.monotonic()
            if remaining<=0:break
            if self.conn.poll(min(.05,remaining)):return self.conn.recv_bytes(maxlength)
        raise AuthenticationError('Pet authentication timed out or was cancelled')
    def send_bytes(self,data):
        if self.stop() or time.monotonic()>=self.until:raise AuthenticationError('Pet authentication timed out')
        self.conn.send_bytes(data)

def connect_raw(name,timeout=1):
    # Same Windows message-mode transport as CPython PipeClient, with an explicit
    # connection deadline instead of its default retry interval.
    import _winapi as w
    until=time.monotonic()+timeout
    while True:
        try:
            w.WaitNamedPipe(name,max(1,round((until-time.monotonic())*1000)))
            handle=w.CreateFile(name,w.GENERIC_READ|w.GENERIC_WRITE,0,w.NULL,w.OPEN_EXISTING,w.FILE_FLAG_OVERLAPPED,w.NULL)
            try:w.SetNamedPipeHandleState(handle,w.PIPE_READMODE_MESSAGE,None,None)
            except Exception:w.CloseHandle(handle);raise
            return PipeConnection(handle)
        except OSError as error:
            if error.winerror not in (w.ERROR_SEM_TIMEOUT,w.ERROR_PIPE_BUSY):raise
            if time.monotonic()>=until:raise TimeoutError('Pet connection timed out') from error

def address(pet):
    identity=str(context.current.data.resolve())+'|'+context.current.host+'|'+context.instance_namespace()
    digest=hashlib.sha256(identity.encode()).hexdigest()[:24]
    return r'\\.\pipe\CodexPets-'+digest+'-'+pet

def key():
    path=context.current.data/'control.key';path.parent.mkdir(parents=True,exist_ok=True)
    try:
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except FileExistsError:pass
    else:
        with os.fdopen(fd,'wb') as stream:stream.write(os.urandom(32))
    for _ in range(20):
        value=path.read_bytes()
        if len(value)==32:return value
        time.sleep(.01)
    raise ValueError('Invalid control key')

class ControlServer:
    def __init__(self,pet):
        self.pending=queue.Queue(maxsize=16);self.stopped=False
        self.address=address(pet);self.authkey=key()
        self.listener=Listener(self.address,family='AF_PIPE',authkey=None)
        self.lock=threading.Lock();self.active=None;self.current_item=None
        self.thread=threading.Thread(target=self.run,daemon=True,name='pet-control');self.thread.start()

    def run(self):
        while not self.stopped:
            try:
                with self.listener.accept() as conn:
                    with self.lock:
                        if self.stopped:break
                        self.active=conn
                    auth=AuthDeadline(conn,stop=lambda:self.stopped)
                    deliver_challenge(auth,self.authkey);answer_challenge(auth,self.authkey)
                    payload=json.loads(AuthDeadline(conn,stop=lambda:self.stopped).recv_bytes(8192))
                    done=threading.Event();item=[payload,done,None,time.monotonic()+9]
                    with self.lock:
                        if self.stopped:break
                        self.current_item=item
                    self.pending.put_nowait(item)
                    if not done.wait(10):reply={'ok':False,'error':'UI did not acknowledge request'}
                    else:reply=item[2]
                    conn.send_bytes(json.dumps(reply).encode())
            except (OSError,ValueError,EOFError,queue.Full,AuthenticationError):continue
            finally:
                with self.lock:self.active=None;self.current_item=None
        self.listener.close()

    def drain(self,handler):
        for _ in range(4):
            try:item=self.pending.get_nowait()
            except queue.Empty:break
            try:
                if time.monotonic()>item[3]:item[2]={'ok':False,'error':'Request expired'}
                else:item[2]=handler(item[0])
            except (ValueError,KeyError,TypeError):item[2]={'ok':False,'error':'Invalid command'}
            finally:item[1].set()

    def close(self):
        with self.lock:
            if self.stopped:return
            self.stopped=True;conn=self.active;item=self.current_item
        if item:
            item[2]={'ok':False,'error':'Pet is closing'};item[1].set()
        # Wake blocking accept without delaying the Tk thread or leaking a listener
        # each time the existing menu switches pets.
        def wake():
            try:
                with connect_raw(self.address,.2):pass
            except (OSError,EOFError,AuthenticationError):pass
        if conn is None:threading.Thread(target=wake,daemon=True).start()
        self.thread.join(.5)
        if self.thread.is_alive():raise TimeoutError('Pet control worker did not stop before deadline')

def send(pet,payload):
    with connect_raw(address(pet)) as conn:
        auth=AuthDeadline(conn);authkey=key()
        answer_challenge(auth,authkey);deliver_challenge(auth,authkey)
        conn.send_bytes(json.dumps(payload).encode())
        if not conn.poll(12):raise TimeoutError('Pet did not acknowledge command')
        return json.loads(conn.recv_bytes(8192))
