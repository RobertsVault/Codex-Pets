"""Bounded resource requests independent of Tk; latest request wins."""
import time
from actions import HOLD,clip_for
from state_engine import StateEngine
class PetController:
    def __init__(self,assets,clock=time.monotonic):
        self.assets=assets;self.engine=StateEngine(clock=clock);self.clock=clock
        self.pending={};self.results={}
    def prepare(self,kind,pet,value):
        if pet not in ('mikan','doubao'):raise ValueError('Unknown pet')
        if kind=='action' and value not in HOLD:raise ValueError('Unknown action')
        clip='idle' if kind=='switch' else clip_for(value)
        if self.assets.frames(pet,clip) is not None:
            self.pending.pop(kind,None);self.results[kind]='resources-ready';return True
        self.pending[kind]=(pet,value,clip,self.clock())
        self.results[kind]='loading';return False
    def poll(self):
        ready={};errors=[]
        for kind,(pet,value,clip,started) in tuple(self.pending.items()):
            if kind=='action' and self.engine.busy:
                self.pending.pop(kind);self.results[kind]='cancelled';continue
            if (pet,clip) in self.assets.errors or self.clock()-started>10:
                self.pending.pop(kind);self.results[kind]='failed'
                errors.append('switch_failed' if kind=='switch' else 'load_failed')
            elif self.assets.frames(pet,clip) is not None:
                self.pending.pop(kind);self.results[kind]='resources-ready';ready[kind]=value
        return ready,errors
