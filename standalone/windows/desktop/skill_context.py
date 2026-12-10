"""Five-minute per-chat host-scoped target lease. No messages or replies stored."""
import hashlib,json,math,time
import context
from settings import write

class ConversationContext:
    TTL=300
    def __init__(self,clock=time.time):
        self.clock=clock
        self.folder=context.current.data/'conversations'/context.current.host

    def path(self,token):
        return self.folder/(hashlib.sha256(token.encode()).hexdigest()+'.json')

    def resolve(self,token):
        try:
            path=self.path(token)
            if path.stat().st_size>1024:raise ValueError('Invalid context')
            value=json.loads(path.read_text('utf-8'))
            stamp=value['at'];pet=value['pet']
            if type(stamp) not in (int,float) or not math.isfinite(stamp) or not 0<=self.clock()-stamp<self.TTL:raise ValueError('Expired context')
            if pet not in ('mikan','doubao'):raise ValueError('Invalid context pet')
            return pet
        except (OSError,ValueError,TypeError,KeyError):
            raise ValueError('No active pet in this chat; name the pet again') from None

    def remember(self,token,pet):
        write(self.path(token),{'pet':pet,'at':self.clock()})
        # Bound local metadata; expired leases never become a global fallback.
        files=[]
        for path in self.folder.glob('*.json'):
            try:files.append((path.stat().st_mtime,path))
            except FileNotFoundError:pass
        files.sort(reverse=True)
        for _,path in files[128:]:
            try:path.unlink()
            except OSError:pass

    def forget(self,token):
        self.path(token).unlink(missing_ok=True)
