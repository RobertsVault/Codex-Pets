"""Current animation frames only; background decode and bounded raw cache."""
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from expanded_animation import load_manifest
import logging

class FrameStore:
    def __init__(self,assets):
        self.assets=assets
        self.manifests={p:load_manifest(assets,p) for p in ('mikan','doubao')}
        self.pool=ThreadPoolExecutor(max_workers=2,thread_name_prefix='pet-frame')
        self.pending={};self.cache=OrderedDict();self.errors=set()
        self.limit=64*1024*1024;self.bytes=0;self.decode_count={}
    def decode(self,pet,clip):
        spec=self.manifests[pet].get(clip)
        path=self.assets/'animations'/(spec['file'] if spec else pet+'/'+clip+'.png')
        count=spec['frames'] if spec else (16 if clip=='look' else 8)
        with Image.open(path) as source:
            image=source.convert('RGBA')
            if image.size!=(192*count,208):raise ValueError('Unexpected current animation strip size')
            frames=[]
            for i in range(count):
                frame=image.crop((i*192,0,(i+1)*192,208))
                frame.info['frame_key']=(pet,clip,i);frames.append(frame)
        return frames
    def put(self,key,frames):
        size=len(frames)*192*208*4
        if key in self.cache:self.bytes-=len(self.cache.pop(key))*192*208*4
        self.cache[key]=frames;self.bytes+=size
        while self.bytes>self.limit:
            victim=next((k for k in self.cache if k[1]!='idle'),None)
            if victim is None:break
            self.bytes-=len(self.cache.pop(victim))*192*208*4
        return frames
    def first_idle(self,pet):
        # The sole synchronous decode: nine small idle cells, no Tk copies.
        return self.put((pet,'idle'),self.decode(pet,'idle'))
    def request(self,pet,clip):
        key=(pet,clip)
        if key not in self.cache and key not in self.pending and key not in self.errors:
            self.pending[key]=self.pool.submit(self.decode,pet,clip)
            self.decode_count[key]=self.decode_count.get(key,0)+1
    def frames(self,pet,clip):
        key=(pet,clip)
        if key in self.cache:self.cache.move_to_end(key);return self.cache[key]
        self.request(pet,clip)
        future=self.pending.get(key)
        if future and future.done():
            del self.pending[key]
            try:return self.put(key,future.result())
            except Exception:
                self.errors.add(key);logging.exception('Animation unavailable: %s/%s',pet,clip)
        return None
    def warm_essential(self,pet):
        other='mikan' if pet=='doubao' else 'doubao'
        self.request(other,'idle')
        for p in (pet,other):
            for clip in ('coding','waiting','celebrate','failed','review'):self.request(p,clip)
    def warm_rest(self):
        for pet in self.manifests:
            for clip in (*self.manifests[pet],'run','run-left','look'):self.request(pet,clip)
    def harvest(self):
        for pet,clip in tuple(self.pending):
            if self.pending[(pet,clip)].done():self.frames(pet,clip)
    def close(self):self.pool.shutdown(wait=False,cancel_futures=True)
