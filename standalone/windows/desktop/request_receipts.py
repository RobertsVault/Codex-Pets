"""Bounded five-minute in-process idempotency receipts."""
import hashlib,json,re,time,logging
from collections import OrderedDict

class RequestReceipts:
    def __init__(self,clock=time.monotonic):self.clock=clock;self.items=OrderedDict()
    def dispatch(self,payload,handler):
        if not isinstance(payload,dict) or not isinstance(payload.get('id'),str) or not re.fullmatch('[0-9a-f]{32}',payload['id']):raise ValueError('Invalid request id')
        now=self.clock()
        for key,(_,_,stamp) in list(self.items.items()):
            if now-stamp>=300:del self.items[key]
        key=payload['id'];fingerprint=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).digest()
        if key in self.items:
            old,answer,_=self.items[key]
            if fingerprint!=old:raise ValueError('Request id reused with different command')
            return {**answer,'duplicate':True}
        self.items[key]=(fingerprint,{'ok':False,'id':key,'outcome':'pending'},now)
        try:answer=handler(payload)
        except Exception as error:
            # A handler may have changed the UI before persistence failed. Keep
            # the uncertain receipt instead of allowing the same ID to run again.
            logging.warning('Command did not return a complete receipt: %s',type(error).__name__)
            answer={'ok':False,'id':key,'outcome':'unknown','error':type(error).__name__,'message':str(error)[:256]}
        self.items[key]=(fingerprint,answer,now)
        while len(self.items)>128:self.items.popitem(last=False)
        return answer
