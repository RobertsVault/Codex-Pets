"""Temporary skill presentation; task state continues updating underneath."""
import time
from actions import HOLD,INTERACTIONS,clip_for

class RemoteActions:
    def __init__(self,assets,clock=time.monotonic):
        self.assets=assets;self.clock=clock;self.current=None

    def request(self,pet,state,request_id):
        if state not in INTERACTIONS:raise ValueError('Unsupported action')
        self.current={'id':request_id,'pet':pet,'state':state,'status':'loading','requested':self.clock()}
        self.assets.frames(pet,clip_for(state))

    def cancel(self):
        if self.current and self.current['status'] in ('loading','running'):self.current['status']='cancelled'

    def update(self,pet):
        item=self.current
        if not item or item['status'] not in ('loading','running'):return None
        if item['pet']!=pet:self.cancel();return None
        now=self.clock();clip=clip_for(item['state'])
        if item['status']=='loading':
            if (pet,clip) in self.assets.errors or now-item['requested']>10:item['status']='failed';return None
            if self.assets.frames(pet,clip) is None:return None
            item['status']='running';item['until']=now+HOLD[item['state']]
        if now>=item['until']:item['status']='completed';return None
        return item['state']

    def status(self):
        return {k:v for k,v in (self.current or {}).items() if k in ('id','state','status')}
