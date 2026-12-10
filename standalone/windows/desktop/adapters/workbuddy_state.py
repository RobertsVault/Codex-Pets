"""WB lifecycle ordering and orphan recovery, independent of animation timing."""
import time

class WorkBuddyState:
    # A missing hook must not keep the desktop busy forever. Silence is not success.
    LEASE={'coding':15*60,'waiting':60*60}
    def __init__(self,clock=time.monotonic):
        self.clock=clock;self.sessions={}

    def accept(self,event):
        sid=event['session'];kind=event.get('lifecycle');generation=event.get('generation')
        old=self.sessions.get(sid)
        retired=list(old.get('retired',[])) if old else []
        if generation and generation in retired:return False
        if old:
            if event['at']<old['at']:return False
            if old['closed'] and generation and generation==old['generation'] and kind=='UserPromptSubmit':return False
            if generation and old['generation'] and generation!=old['generation'] and kind!='UserPromptSubmit':return False
            if old['closed'] and kind not in ('UserPromptSubmit','SessionEnd','Stop','StopFailure'):
                return False
            if old['generation'] and generation!=old['generation'] and kind=='UserPromptSubmit':retired.append(old['generation'])
        if generation and event['state'] in ('idle','celebrate','failed'):retired.append(generation)
        self.sessions[sid]={'at':event['at'],'seen':self.clock(),'task':event['task'],
            'state':event['state'],'generation':generation,
            'retired':list(dict.fromkeys(retired))[-32:],
            'closed':event['state'] in ('idle','celebrate','failed')}
        return True

    def expire(self):
        now=self.clock();expired=[]
        for sid,item in list(self.sessions.items()):
            lease=self.LEASE.get(item['state'])
            if lease and not item['closed'] and now-item['seen']>=lease:
                expired.append(item['task']);item['state']='idle';item['seen']=now
            elif item['state'] not in self.LEASE and now-item['seen']>86400:
                del self.sessions[sid]
        return expired
