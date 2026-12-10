from __future__ import annotations
import ctypes
import json
import math
from pathlib import Path
import random
import sys
import time
import tkinter as tk
from events import EventReader, data_dir
from actions import HOLD
from actions import INTERACTIONS,clip_for
from i18n import tr
from expanded_animation import frame_index
from frame_store import FrameStore
from controller import PetController
from alpha_window import AlphaWindow,register_private_fonts
from pretty_menu import Menu
from layout import metrics

# Layered-window pixels and Tk geometry must use the same physical coordinates.
if sys.platform=='win32':
    import display
    display.enable_dpi()

APP=Path(__file__).resolve().parent
class Companion:
    def __init__(self,pet='doubao',hidden=False,language=None):
        self.pet=pet
        self.ui_font=register_private_fonts()
        from lifecycle import Window
        self.root=Window()
        # Never map the ordinary Tk background before the alpha surface exists.
        self.root.withdraw()
        self.root.report_callback_exception=lambda *error:__import__('logging').error('Pet callback failed',exc_info=error)
        self.root.update_idletasks()
        self.dpi=display.dpi(self.root)
        self.root.overrideredirect(True)
        self.root.configure(bg='#ff00ff')
        self.root.attributes('-topmost',True)
        self.canvas=tk.Canvas(self.root,width=340,height=350,bg='#ff00ff',highlightthickness=0)
        self.canvas.pack()
        self.reader=EventReader()
        from adapters.workbuddy_state import WorkBuddyState
        self.wb_state=WorkBuddyState()
        self.settings_path=data_dir()/(pet+'-settings.json')
        from settings import read
        self.settings=read(self.settings_path,{'language':'zh','scale':1.0,'affection':0,'roaming':False,'gaze':True,'x':self.root.winfo_screenwidth()-455,'y':self.root.winfo_screenheight()-500})
        import launch_state
        preferred=language or launch_state.language(self.settings.get('language','zh'))
        self.language_check=0
        self.language=tk.StringVar(value=preferred if preferred in ('zh','zh-TW','en') else 'zh')
        saved_scale=self.settings.get('scale',1.0)
        self.scale=tk.DoubleVar(value=saved_scale if saved_scale in (1,1.5,2) else 1.0)
        self.root.title(self.text('window',name=self.text('name_'+pet)))
        self.roaming=tk.BooleanVar(value=bool(self.settings.get('roaming',False)))
        self.gaze=tk.BooleanVar(value=bool(self.settings.get('gaze',True)))
        self.sound_enabled=tk.BooleanVar(value=__import__('settings').read(self.settings_path,{'sound':False})['sound'])
        from sound_player import SoundPlayer
        self.sounds=SoundPlayer(APP/'assets/audio');self.sound_event=None
        self.follow=tk.BooleanVar(value=True)
        self.topmost=tk.BooleanVar(value=True)
        self.direction=1
        self.dragging=False
        self.drag_start=None
        self.click_job=None;self.last_click=None
        self.affection=int(self.settings.get('affection',0))
        self.started=time.monotonic()
        self.clip_epoch=self.started
        self.next_roam=self.started+10
        self.previous=None
        self.status_key=None;self.status_until=0
        self.hover_job=None
        self.closed=False
        self.after_jobs=[]
        self.assets=FrameStore(APP/'assets')
        self.assets.first_idle(pet)
        self.controller=PetController(self.assets);self.engine=self.controller.engine
        from remote_actions import RemoteActions
        self.remote_actions=RemoteActions(self.assets)
        self.load_pet_assets(pet)
        self.visible_frame=self.assets.frames(pet,'idle')[0]
        self.visible_clip=(pet,'idle')
        self.menu=self.make_menu()
        width,height=self.viewport_size()
        self.canvas.configure(width=width,height=height)
        area=display.workarea(self.settings.get('x',0),self.settings.get('y',0))
        x,y=display.clamp(int(self.settings.get('x',area[2]-width-30)),int(self.settings.get('y',area[3]-height-30)),width,height,area)
        # Set Tk's pending map geometry too; native placement alone is lost on show.
        # A plus followed by a negative value means an absolute virtual-screen position.
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        display.place(self.root,x,y,width,height)
        self.canvas.bind('<ButtonPress-1>',self.drag_begin)
        self.canvas.bind('<B1-Motion>',self.drag_move)
        self.canvas.bind('<ButtonRelease-1>',self.drag_end)
        self.canvas.bind('<Button-2>',lambda e:self.interact('eating'))
        self.canvas.bind('<Button-3>',self.popup)
        self.canvas.bind('<Enter>',self.enter)
        self.canvas.bind('<Leave>',self.leave)
        self.root.bind('<Escape>',lambda e:self.close())
        self.root.bind('<space>',lambda e:self.interact('petting'))
        self.alpha_window=AlphaWindow(self.root,self.render_scale(),self.dpi/96)
        self.tick()
        if not hidden:
            if not self.alpha_window.has_presented:raise RuntimeError('First transparent frame was not submitted')
            self.root.deiconify()
            self.root.update_idletasks()
            self.alpha_window.present(*self.alpha_window.last_args)
            self.sound_event=('summon',None)
        self.poll()
        self.after_jobs.append(self.root.after_idle(lambda:self.assets.warm_essential(self.pet)))
        self.after_jobs.append(self.root.after(500,self.assets.warm_rest))

    def load_pet_assets(self,pet):
        self.expanded_clips=self.assets.manifests[pet]
        self.look_current=0;self.look_changed=0;self.look_seen=0

    def switch_pet(self,pet):
        self.cancel_click()
        if pet==self.pet:return
        if not self.controller.prepare('switch',pet,pet):return
        mutex=acquire_pet(pet)
        if not mutex:
            from tkinter import messagebox
            messagebox.showinfo(self.text('switch_pet'),self.text('already_running'),parent=self.root)
            return
        self.load_pet_assets(pet)
        self.save_settings()
        self.sounds.cancel();self.sound_event=None
        self.pet=pet
        self.remote_actions.cancel()
        if getattr(self,'control',None):
            from control_channel import ControlServer
            self.control.close();self.control=ControlServer(pet)
        self.settings_path=data_dir()/(pet+'-settings.json')
        self.sound_enabled.set(__import__('settings').read(self.settings_path,{'sound':False})['sound'])
        try:self.affection=int(json.loads(self.settings_path.read_text(encoding='utf-8')).get('affection',0))
        except (OSError,ValueError,TypeError):self.affection=0
        global _mutex
        release_pet(_mutex);_mutex=mutex
        if getattr(self,'runtime_ready',None):
            import launch_state
            from context import current,instance_namespace
            launch_state.close(self.runtime_ready)
            self.runtime_ready=launch_state.event(launch_state.runtime_name(current.host,pet));launch_state.K.SetEvent(self.runtime_ready)
        self.previous=None;self.clip_epoch=time.monotonic()
        self.visible_frame=self.assets.frames(pet,'idle')[0];self.visible_clip=(pet,'idle')
        self.root.title(self.text('window',name=self.text('name_'+pet)))
        self.menu.entryconfigure(0,label=self.text('switch_pet')+' · '+self.text('name_'+('mikan' if pet=='doubao' else 'doubao')))
        self.save_settings()

    def make_menu(self):
        menu=Menu(self.root,tearoff=False,font=self.menu_font())
        menu.add_command(label=self.text('switch_pet')+' · '+self.text('name_'+('mikan' if self.pet=='doubao' else 'doubao')),command=lambda:self.root.after_idle(lambda:self.switch_pet('mikan' if self.pet=='doubao' else 'doubao')))
        menu.add_separator()
        actions=Menu(menu,tearoff=False,font=self.menu_font())
        menu.add_cascade(label=self.text('actions'),menu=actions)
        for state in INTERACTIONS:
            actions.add_command(label=self.text('minimum',name=self.text('state_'+state),seconds=HOLD[state]),command=lambda s=state:self.interact(s))
        demo=Menu(menu,tearoff=False,font=self.menu_font())
        for state in ('idle','coding','waiting','review','celebrate','failed'):
            demo.add_command(label=self.text('state_'+state),command=lambda s=state:self.demo(s))
        menu.add_cascade(label=self.text('demo_menu'),menu=demo)
        menu.add_separator()
        options=Menu(menu,tearoff=False,font=self.menu_font())
        menu.add_cascade(label=self.text('options'),menu=options)
        options.add_checkbutton(label=self.text('follow'),variable=self.follow,command=self.set_follow)
        options.add_checkbutton(label=self.text('roam'),variable=self.roaming)
        options.add_checkbutton(label=self.text('gaze'),variable=self.gaze)
        options.add_checkbutton(label=self.text('sound'),variable=self.sound_enabled,command=self.set_sound)
        options.add_checkbutton(label=self.text('topmost'),variable=self.topmost,command=lambda:self.root.attributes('-topmost',self.topmost.get()))
        sizes=Menu(menu,tearoff=False,font=self.menu_font())
        for value in (1,1.5,2):
            sizes.add_radiobutton(label=f'{value:g}×',value=value,variable=self.scale,command=self.apply_scale)
        menu.add_cascade(label=self.text('size'),menu=sizes)
        languages=Menu(menu,tearoff=False,font=self.menu_font())
        for value,label in (('zh','简体中文'),('zh-TW','繁體中文'),('en','English')):
            languages.add_radiobutton(label=label,value=value,variable=self.language,command=lambda:self.root.after_idle(self.apply_language))
        menu.add_cascade(label=self.text('language'),menu=languages)
        options.add_command(label=self.text('reset'),command=self.reset)
        menu.add_command(label=self.text('launcher'),command=self.open_launcher)
        menu.add_command(label=self.text('exit'),command=self.close)
        return menu

    def text(self,key,**values):
        return tr(self.language.get(),key,**values)

    def menu_font(self):
        return (self.ui_font,-round(14*self.dpi/96))

    def open_launcher(self):
        import subprocess
        command=[sys.executable] if getattr(sys,'frozen',False) else [sys.executable,str(APP/'app.py')]
        subprocess.Popen(command+['--launcher'],creationflags=subprocess.CREATE_NO_WINDOW)

    def render_scale(self):
        area=display.workarea(self.root.winfo_x()+self.root.winfo_width()//2,self.root.winfo_y()+self.root.winfo_height()//2)
        return max(.25,min(self.scale.get(),(area[2]-area[0]-24)/340,(area[3]-area[1]-24)/350))

    def viewport_size(self):
        scale=self.render_scale()
        return metrics(scale,self.dpi/96)['size']

    def apply_scale(self):
        old=self.alpha_window.scale
        new=self.render_scale()
        width,height=self.viewport_size()
        x=self.root.winfo_x()+(self.alpha_window.width-width)/2
        y=self.root.winfo_y()+180*(old-new)
        area=display.workarea(self.root.winfo_x()+self.root.winfo_width()//2,self.root.winfo_y()+self.root.winfo_height()//2)
        x,y=display.clamp(x,y,width,height,area)
        self.canvas.configure(width=width,height=height)
        display.place(self.root,x,y,width,height)
        self.alpha_window.set_scale(new,self.dpi/96)
        self.save_settings()

    def refresh_display(self):
        current=display.dpi(self.root)
        changed=current!=self.dpi
        self.dpi=current
        if changed or abs(self.alpha_window.scale-self.render_scale())>.001:
            self.apply_scale()
        if changed:
            old=self.menu;self.menu=self.make_menu();old.destroy()

    def apply_language(self,persist=True):
        if persist:__import__('launch_state').save_language(self.language.get())
        # Change presentation only: retain tasks, animation phase and hold timers.
        previous=self.menu
        self.menu=self.make_menu()
        previous.destroy()
        self.root.title(self.text('window',name=self.text('name_'+self.pet)))
        self.save_settings()

    def notify(self,key):
        self.status_key=key;self.status_until=time.monotonic()+6

    def interact(self,state):
        self.start_interaction(state,__import__('uuid').uuid4().hex)
        self.affection+=1
        self.notify('state_'+state)

    def start_interaction(self,state,request_id):
        self.cancel_click();self.controller.pending.pop('action',None)
        self.engine.manual=None
        self.remote_actions.request(self.pet,state,request_id)
        self.sounds.cancel();self.sound_event=(state,state) if state in ('ball','petting') else None
        self.clip_epoch=time.monotonic()

    def demo(self,state):
        self.remote_actions.cancel()
        self.sounds.cancel();self.sound_event=None
        self.follow.set(False)
        self.engine.follow=False
        self.engine.tasks.clear()
        self.engine.reset()
        if state in ('coding','waiting'): self.engine.interact(state,seconds=10**9)
        elif state!='idle': self.engine.interact(state)
        self.clip_epoch=time.monotonic()
        self.notify('demo_notice')

    def set_follow(self):
        self.engine.follow=self.follow.get()
        self.engine.reset()
        self.notify('follow_on' if self.follow.get() else 'follow_off')

    def reset(self):
        self.remote_actions.cancel()
        self.sounds.cancel();self.sound_event=None
        self.engine.tasks.clear()
        self.engine.reset()
        self.notify('reset_notice')

    def popup(self,event):
        self.cancel_click()
        self.dragging=True
        try:
            self.refresh_display()
            self.menu.update_idletasks()
            area=display.workarea(event.x_root,event.y_root)
            x,y=display.clamp(event.x_root,event.y_root,self.menu.winfo_reqwidth(),self.menu.winfo_reqheight(),area)
            self.menu.tk_popup(x,y)
        finally:self.dragging=False

    def enter(self,event):
        self.leave(event)
        self.hover_job=self.root.after(1200,self.hover)

    def hover(self):
        self.hover_job=None
        if self.engine.update().state=='idle' and self.remote_actions.status().get('status') not in ('loading','running'):self.interact('begging')

    def leave(self,event):
        if self.hover_job is not None:self.root.after_cancel(self.hover_job);self.hover_job=None
        # Never cancel a gesture merely because the pointer moved away.

    def drag_begin(self,event):
        self.dragging=True
        self.drag_start=(event.x_root,event.y_root,self.root.winfo_x(),self.root.winfo_y())
        self.drag_distance=0
        self.drag_last_pointer=(event.x_root,event.y_root)

    def drag_move(self,event):
        if self.drag_start is None:return
        x,y,wx,wy=self.drag_start
        dx,dy=event.x_root-x,event.y_root-y
        self.drag_distance=max(self.drag_distance,abs(dx)+abs(dy))
        movement=event.x_root-self.drag_last_pointer[0]
        if movement:self.direction=1 if movement>0 else -1
        self.drag_last_pointer=(event.x_root,event.y_root)
        if self.drag_distance>=7:
            self.cancel_click()
            self.assets.request(self.pet,clip_for('run',self.direction))
        width,height=self.viewport_size()
        nx,ny=display.clamp(wx+dx,wy+dy,width,height,display.workarea(event.x_root,event.y_root))
        display.place(self.root,nx,ny)

    def drag_end(self,event):
        self.dragging=False
        if self.drag_start is not None and self.drag_distance<7:self.release_click(event)
        self.drag_start=None

    def release_click(self,event):
        now=time.monotonic()
        point=(getattr(event,'x_root',self.root.winfo_pointerx()),getattr(event,'y_root',self.root.winfo_pointery()))
        interval=ctypes.windll.user32.GetDoubleClickTime()/1000
        if self.click_job is not None:
            self.root.after_cancel(self.click_job);self.click_job=None
            old_time,old_point=self.last_click
            if now-old_time<=interval and abs(point[0]-old_point[0])<=8 and abs(point[1]-old_point[1])<=8:
                self.last_click=None;self.interact('ball');return
            self.interact('petting')
        self.last_click=(now,point)
        def single():
            self.click_job=None;self.last_click=None;self.interact('petting')
        self.click_job=self.root.after(round(interval*1000),single)

    def cancel_click(self):
        if self.click_job is not None:self.root.after_cancel(self.click_job)
        self.click_job=None;self.last_click=None

    def poll(self):
        import context
        for event in self.reader.poll():
            if context.current.host=='workbuddy' and not self.wb_state.accept(event):continue
            self.engine.task(event['task'],event['state'])
            if event['state']=='idle':
                # SessionEnd may omit turn_id; clear all tasks in that session.
                for key in getattr(self,'sessions',{}).get(event['session'],set()):
                    self.engine.task(key,'idle')
            if not hasattr(self,'sessions'):self.sessions={}
            self.sessions.setdefault(event['session'],set()).add(event['task'])
        if context.current.host=='workbuddy':
            for key in self.wb_state.expire():self.engine.task(key,'idle')
        self.engine.prune()
        for session,keys in list(getattr(self,'sessions',{}).items()):
            keys.intersection_update(self.engine.tasks)
            if not keys:del self.sessions[session]
        self.after_jobs.append(self.root.after(400,self.poll))

    def tick(self):
        if getattr(self,'control',None):self.control.drain(self.control_command)
        self.assets.harvest()
        ready,errors=self.controller.poll()
        for key in errors:self.notify(key)
        if 'switch' in ready:self.switch_pet(ready['switch'])
        if 'action' in ready:self.interact(ready['action'])
        self.refresh_display()
        now=time.monotonic()
        if now-self.language_check>1:
            self.language_check=now
            selected=__import__('launch_state').language(self.language.get())
            if selected!=self.language.get():
                self.language.set(selected);self.apply_language(persist=False)
        display=self.engine.update()
        if self.roaming.get() and display.state=='idle' and now>=self.next_roam:
            self.engine.roam(random.choice(('run','trot')))
            self.next_roam=now+random.uniform(12,18)
            display=self.engine.update()
        # Dragging changes presentation only, never the task/manual state.
        drag_running=self.dragging and self.drag_start is not None and self.drag_distance>=7
        skill_state=self.remote_actions.update(self.pet)
        state='run' if drag_running else (skill_state or display.state)
        if state!=self.previous:self.started=now;self.clip_epoch=now;self.previous=state
        clip=clip_for(state,self.direction)
        frames=self.assets.frames(self.pet,clip)
        if frames is not None:
            if self.visible_clip!=(self.pet,clip):self.clip_epoch=now;self.visible_clip=(self.pet,clip)
            index=frame_index(self.expanded_clips[clip],now-self.clip_epoch) if clip in self.expanded_clips else int((now-self.started)*(8 if state=='run' else 5))%len(frames)
            self.visible_frame=frames[index]
        image=self.visible_frame
        if state=='idle' and self.gaze.get() and not self.dragging and now-self.clip_epoch>=3:
            looks=self.assets.frames(self.pet,'look')
            if looks:
                px,py=self.root.winfo_pointerxy()
                dx=px-(self.root.winfo_x()+self.alpha_window.width/2)
                dy=py-(self.root.winfo_y()+180*self.alpha_window.scale)
                if 12<math.hypot(dx,dy)<500:
                    target=int(math.floor(((math.degrees(math.atan2(dx,-dy))+360)%360)/22.5+.5))%16
                    self.look_seen=now
                    if now-self.look_changed>=.09:
                        difference=(target-self.look_current+8)%16-8
                        if difference:self.look_current=(self.look_current+(1 if difference>0 else -1))%16
                        self.look_changed=now
                    image=looks[self.look_current]
                elif now-self.look_seen<.8:image=looks[self.look_current]
        if state in ('run','trot') and not self.dragging:
            import display as screen
            x=self.root.winfo_x()+round((4 if state=='run' else 2)*self.alpha_window.scale)*self.direction
            area=screen.workarea(self.root.winfo_x()+self.root.winfo_width()//2,self.root.winfo_y()+self.root.winfo_height()//2)
            if x<=area[0] or x+self.viewport_size()[0]>=area[2]:self.direction*=-1
            x,y=screen.clamp(x,self.root.winfo_y(),*self.viewport_size(),area)
            screen.place(self.root,x,y)
        label_state=display.state if (drag_running or skill_state) and self.engine.busy else state
        label=self.text('state_'+label_state)
        if label_state=='waiting':label+=self.text('waiting_suffix')
        elif label_state=='coding':label+=self.text('working_suffix')
        elif display.until>now:label+=self.text('countdown',seconds=math.ceil(display.until-now))
        detail=self.text(self.status_key) if self.status_key and now<self.status_until else self.text('follow_status' if self.follow.get() else 'demo_status')+self.text('affection',value=self.affection)
        self.alpha_window.present(image,180+math.sin((now-self.started)*4)*3,label,detail)
        if self.sound_event and self.root.state()!='withdrawn':
            cue,wanted=self.sound_event
            if wanted is None or (state==wanted and self.visible_clip==(self.pet,clip_for(wanted))):
                self.sounds.request(self.pet,cue,self.sound_enabled.get());self.sound_event=None
        self.after_jobs.append(self.root.after(50,self.tick))
        # Keep only live timer IDs for orderly shutdown.
        if len(self.after_jobs)>100:self.after_jobs=[x for x in self.after_jobs if x in self.root.tk.call('after','info')]

    def control_command(self,payload):
        from request_receipts import RequestReceipts
        if not hasattr(self,'receipts'):self.receipts=RequestReceipts()
        return self.receipts.dispatch(payload,self.apply_control_command)

    def apply_control_command(self,payload):
        import re
        from skill_gate import parse_utterance
        if not isinstance(payload,dict) or not re.fullmatch('[0-9a-f]{32}',payload.get('id','')):raise ValueError('Invalid request')
        fast_request=payload.get('request')
        if fast_request is not None:
            from skill_control import resolve_intent
            if not isinstance(fast_request,dict) or set(fast_request)!={'intent'}:raise ValueError('Invalid fast request')
            command=resolve_intent(fast_request['intent'])
            if command['command'] in ('chat','forget'):raise ValueError('Not a desktop command')
        elif 'intent' in payload:
            from skill_intent import validate
            command=validate(payload['intent'])
            if command['command'] in ('chat','forget'):raise ValueError('Not a desktop command')
        else:command=parse_utterance(payload.get('utterance'))
        if command['pet']!=self.pet:raise ValueError('Wrong pet endpoint')
        op=command['command']
        if op in INTERACTIONS or op in ('hide','exit','cancel'):self.cancel_click()
        if op in INTERACTIONS:
            self.root.deiconify()
            self.start_interaction(op,payload['id'])
        elif op=='cancel':self.remote_actions.cancel();self.sounds.cancel();self.sound_event=None
        elif op=='show':self.root.deiconify();self.sound_event=('summon',None)
        elif op=='hide':self.root.withdraw();self.sounds.cancel();self.sound_event=None
        elif op in ('sound_on','sound_off'):
            self.sound_enabled.set(op=='sound_on');self.set_sound()
        elif op=='exit':self.after_jobs.append(self.root.after(100,self.close))
        self.remote_actions.update(self.pet)
        answer={'ok':True,'running':True,'host':__import__('context').current.host,'pet':self.pet,
            'soundEnabled':self.sound_enabled.get(),
            'audio':self.sounds.status(),
            'taskState':self.engine.update().state,'interaction':self.remote_actions.status(),
            'command':op,'id':payload['id']}
        if fast_request is not None:
            from skill_control import record_result
            try:record_result(command,answer)
            except OSError:
                __import__('logging').exception('Interaction accepted but chat context could not be saved')
                answer['contextSaved']=False
            answer['transport']='pipe'
        return answer

    def close(self):
        if self.closed:return
        self.closed=True
        from lifecycle import cleanup,dispose_tk
        def timers():
            self.menu.dismiss()
            self.cancel_click();self.leave(None)
            for job in self.root.tk.call('after','info'):
                try:self.root.after_cancel(job)
                except tk.TclError:pass
            self.after_jobs.clear()
        self.shutdown_errors=cleanup([
            ('timers',timers),('settings',self.save_settings),
            ('audio',self.sounds.close),
            ('control',lambda:getattr(self,'control',None) and self.control.close()),
            ('frames',self.assets.close),('alpha',self.alpha_window.close),
            ('tk',lambda:dispose_tk(self))])

    def save_settings(self):
        from settings import write
        write(self.settings_path,{'x':self.root.winfo_x(),'y':self.root.winfo_y(),
            'affection':self.affection,'roaming':self.roaming.get(),'gaze':self.gaze.get(),
            'language':self.language.get(),'scale':self.scale.get(),'sound':self.sound_enabled.get()})

    def set_sound(self):
        if not self.sound_enabled.get():self.sounds.cancel();self.sound_event=None
        self.save_settings()

_mutex=None
def acquire_pet(pet):
    from context import current,instance_namespace
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateMutexW.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_wchar_p]
    kernel.CreateMutexW.restype=ctypes.c_void_p
    handle=kernel.CreateMutexW(None,False,'Local\\CodexPets_'+instance_namespace()+current.host+'_'+pet)
    if not handle:raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error()==183:
        release_pet(handle);return None
    return handle
def release_pet(handle):
    if handle:
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.CloseHandle.argtypes=[ctypes.c_void_p]
        kernel.CloseHandle(handle)
def main(pet='doubao',language=None,ready_event=None):
    global _mutex
    if sys.platform!='win32':raise RuntimeError('Windows is required')
    _mutex=acquire_pet(pet)
    import launch_state
    from context import current,instance_namespace
    if not _mutex:
        if launch_state.running_ready(current.host,pet):launch_state.signal(ready_event)
        return
    runtime=None
    try:
        app=Companion(pet,language=language)
        from control_channel import ControlServer
        app.control=ControlServer(pet)
        app.root.update_idletasks()
        runtime=launch_state.event(launch_state.runtime_name(current.host,pet))
        app.runtime_ready=runtime
        launch_state.K.SetEvent(runtime)
        launch_state.signal(ready_event)
        app.root.mainloop()
    finally:
        launch_state.close(getattr(locals().get('app'),'runtime_ready',runtime));release_pet(_mutex);_mutex=None

if __name__=='__main__':
    from app import main as entry
    raise SystemExit(entry())
