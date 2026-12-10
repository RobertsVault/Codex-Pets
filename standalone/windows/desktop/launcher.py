"""Summoning panel and opt-in remembered launch."""
import subprocess,sys,time,tkinter as tk
from pathlib import Path
from PIL import Image,ImageTk
import display,theme,launch_state,context

class Launcher:
    def __init__(self,force=False,language=None):
        self.language=language or launch_state.language()
        display.enable_dpi()
        from lifecycle import Window
        self.root=Window();self.root.withdraw();self.root.title('Codex Pets · '+self.text('summon_title'))
        self.root.configure(bg=theme.BG);self.root.resizable(False,False)
        p=launch_state.load()
        self.host=tk.StringVar(value=p['host'] if p['host'] in context.installed_hosts() else next(iter(context.installed_hosts()),'codex'));self.pet=tk.StringVar(value=p['pet'])
        self.remember=tk.BooleanVar(value=bool(p.get('remember')))
        if p['host'] not in context.installed_hosts():self.remember.set(False)
        self.status=tk.StringVar(value=self.text('summon_hint'))
        self.current_dpi=display.dpi(self.root);self.pending=None
        self.root.report_callback_exception=lambda *error:__import__('logging').error('Launcher callback failed',exc_info=error)
        self.build()
        self.root.protocol('WM_DELETE_WINDOW',self.close)
        if self.remember.get() and not force:self.root.after(50,self.launch)
        else:self.root.deiconify()
        self.root.after(300,self.refresh_dpi)
    def text(self,key):
        from i18n import tr
        return tr(self.language,key)
    def choose_language(self,value):
        if self.pending:return
        launch_state.save_language(value);self.language=value
        self.status.set(self.text('summon_hint'));self.build()
    def px(self,n):return max(1,round(n*self.current_dpi/96))
    def font(self,n=13,bold=False):return ('Microsoft YaHei UI',-self.px(n),'bold' if bold else 'normal')
    def paw(self,parent,color):
        c=tk.Canvas(parent,width=self.px(42),height=self.px(38),bg=theme.BG,highlightthickness=0)
        for x,y,w,h in ((13,17,17,14),(3,9,9,11),(13,1,9,12),(24,3,9,12),(32,13,8,10)):
            c.create_oval(*(self.px(v) for v in (x,y,x+w,y+h)),fill=color,outline='')
        return c
    def build(self):
        if hasattr(self,'box'):__import__('lifecycle').destroy_tree(self.box)
        self.root.title('Codex Pets · '+self.text('summon_title'))
        self.box=tk.Frame(self.root,bg=theme.BG,padx=self.px(10),pady=self.px(12));self.box.pack()
        header=tk.Frame(self.box,bg=theme.BG);header.pack(fill='x')
        self.paw(header,'#e7a48d').pack(side='left')
        tk.Label(header,text=self.text('summon_title'),font=self.font(18,True),fg=theme.INK,bg=theme.BG).pack(side='left',expand=True,padx=self.px(12))
        self.paw(header,'#c9a274').pack(side='right')
        source=Image.open(Path(__file__).resolve().parent/'assets/ui/github-preview.png')
        area=display.workarea(self.root.winfo_x(),self.root.winfo_y())
        width=min(self.px(320),area[2]-area[0]-self.px(80))
        source.thumbnail((width,self.px(130)),Image.Resampling.LANCZOS)
        self.preview=ImageTk.PhotoImage(source)
        tk.Label(self.box,image=self.preview,bg=theme.BG).pack(pady=(self.px(8),self.px(12)))
        tk.Label(self.box,text=self.text('summon_subtitle'),font=self.font(12),fg=theme.MUTED,bg=theme.BG).pack()
        hosts=tk.Frame(self.box,bg=theme.BG);hosts.pack(fill='x',pady=(self.px(10),self.px(8)))
        tk.Label(hosts,text=self.text('host'),font=self.font(),fg=theme.INK,bg=theme.BG).pack(side='left',padx=(0,self.px(12)))
        for text,value in (('Codex','codex'),('WorkBuddy','workbuddy')):
            tk.Radiobutton(hosts,text=text,value=value,variable=self.host,state='normal' if value in context.installed_hosts() else 'disabled',**self.choice_style()).pack(side='left',padx=self.px(5))
        pets=tk.Frame(self.box,bg=theme.BG);pets.pack(fill='x',pady=self.px(6))
        for text,value in ((self.text('name_doubao'),'doubao'),(self.text('name_mikan'),'mikan')):
            tk.Radiobutton(pets,text=text,value=value,variable=self.pet,**self.choice_style()).pack(side='left',expand=True)
        tk.Checkbutton(self.box,text=self.text('remember'),variable=self.remember,command=self.remember_changed,**self.choice_style()).pack(anchor='w',pady=self.px(12))
        locales=tk.Frame(self.box,bg=theme.BG);locales.pack(pady=(0,self.px(8)))
        for value,label in (('zh','简体中文'),('zh-TW','繁體中文'),('en','English')):
            tk.Button(locales,text=label,command=lambda v=value:self.choose_language(v),font=self.font(11),bg=theme.CARD,fg=theme.INK,relief='flat').pack(side='left',padx=self.px(4))
        self.button=tk.Button(self.box,text=self.text('summon_button'),command=self.launch,font=self.font(16,True),fg='white',bg=theme.ACCENT,activebackground='#bd6952',activeforeground='white',relief='flat',bd=0,pady=self.px(9),cursor='hand2')
        self.button.pack(fill='x')
        tk.Label(self.box,textvariable=self.status,font=self.font(12),fg=theme.MUTED,bg=theme.BG,wraplength=width).pack(pady=(self.px(10),0))
    def choice_style(self):
        return dict(font=self.font(),fg=theme.INK,bg=theme.BG,activebackground=theme.BG,selectcolor=theme.CARD,highlightthickness=0)
    def remember_changed(self):
        if not self.remember.get():launch_state.save(self.host.get(),self.pet.get(),False)
    def refresh_dpi(self):
        if not self.root.winfo_exists():return
        selected=launch_state.language(self.language)
        if selected!=self.language and not self.pending:
            self.language=selected;self.status.set(self.text('summon_hint'));self.build()
        value=display.dpi(self.root)
        if value!=self.current_dpi and not self.pending:self.current_dpi=value;self.build()
        self.root.after(300,self.refresh_dpi)
    def launch(self):
        if self.pending:return
        if self.host.get() not in context.installed_hosts():
            self.root.deiconify();self.status.set(self.text('host_missing'));return
        name,handle=launch_state.request()
        command=[sys.executable] if getattr(sys,'frozen',False) else [sys.executable,str(Path(__file__).with_name('app.py'))]
        self.selection=(self.host.get(),self.pet.get(),self.remember.get())
        command+=['--host',self.selection[0],'--pet',self.selection[1],'--ready-event',name,'--language',self.language,'--quiet']
        try:process=subprocess.Popen(command,creationflags=subprocess.CREATE_NO_WINDOW)
        except OSError:
            launch_state.close(handle);self.root.deiconify();self.status.set(self.text('summon_failed'));return
        self.pending=(process,handle,time.monotonic())
        self.button.configure(state='disabled');self.status.set(self.text('summon_loading'))
        self.root.after(100,self.check_ready)
    def check_ready(self):
        if not self.pending:return
        process,handle,started=self.pending
        if launch_state.ready(handle):
            launch_state.save(*self.selection);self.close();return
        if process.poll() is not None or time.monotonic()-started>30:
            launch_state.close(handle);self.pending=None
            self.button.configure(state='normal');self.root.deiconify()
            self.status.set(self.text('summon_timeout'));return
        self.root.after(100,self.check_ready)
    def close(self):
        if getattr(self,'closed',False):return
        self.closed=True
        if self.pending:launch_state.close(self.pending[1]);self.pending=None
        for job in self.root.tk.call('after','info'):
            try:self.root.after_cancel(job)
            except tk.TclError:pass
        from lifecycle import dispose_tk
        dispose_tk(self)
def main(force=False,language=None):
    app=Launcher(force=force,language=language);app.root.mainloop()
