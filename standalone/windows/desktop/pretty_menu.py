"""Text-only popup; explicit independent mark, label and arrow columns."""
import tkinter as tk
import display,theme
import ctypes
from ctypes import wintypes

def pointer_button():
    user=ctypes.windll.user32
    point=wintypes.POINT();user.GetCursorPos(ctypes.byref(point))
    return bool(user.GetAsyncKeyState(1)&0x8000),point.x,point.y

class Menu(tk.Toplevel):
    def __init__(self,master,tearoff=False,font=None,**kw):
        super().__init__(master,bg=theme.LINE,bd=1)
        self.withdraw();self.overrideredirect(True);self.attributes('-topmost',True)
        self.items=[];self.rows=[];self.current=-1
        self.watch_job=None;self.left_down=False
        self.parent_menu=master if isinstance(master,Menu) else None
        self.menu_font=font or ('Segoe UI',-14);self.factor=abs(self.menu_font[1])/14
        self.body=tk.Frame(self,bg=theme.CARD,padx=5,pady=5);self.body.pack(fill='both',expand=True)
        self.bind('<Escape>',lambda e:self.root_menu().dismiss())
        self.bind('<Down>',lambda e:self.navigate(1));self.bind('<Up>',lambda e:self.navigate(-1))
        self.bind('<Home>',lambda e:self.select_first())
        self.bind('<Return>',lambda e:self.invoke(self.current))
        self.bind('<Right>',lambda e:self.open_child(self.current))
        self.bind('<Left>',lambda e:self.back())
        self.bind('<ButtonPress-1>',self.outside)
    def root_menu(self):return self.parent_menu.root_menu() if self.parent_menu else self
    def add(self,kind,**data):
        data['type']=kind;self.items.append(data)
        if kind=='separator':
            row=tk.Frame(self.body,bg=theme.LINE,height=1);row.pack(fill='x',pady=4,padx=8);self.rows.append(row);return
        row=tk.Frame(self.body,bg=theme.CARD);row.pack(fill='x')
        row.grid_columnconfigure(0,minsize=round(30*self.factor))
        row.grid_columnconfigure(1,weight=1)
        row.grid_columnconfigure(2,minsize=round(24*self.factor))
        indicator=tk.Label(row,text='',font=self.menu_font,bg=theme.CARD,fg=theme.ACCENT)
        indicator.grid(row=0,column=0,sticky='nsew')
        label=tk.Label(row,text=data.get('label',''),font=self.menu_font,bg=theme.CARD,fg=theme.INK,anchor='w',padx=5,pady=round(6*self.factor))
        label.grid(row=0,column=1,sticky='nsew')
        arrow=tk.Label(row,text='›' if kind=='cascade' else '',font=self.menu_font,bg=theme.CARD,fg=theme.MUTED)
        arrow.grid(row=0,column=2,sticky='nsew')
        self.rows.append(row);index=len(self.items)-1
        for widget in (row,indicator,label,arrow):
            widget.bind('<Enter>',lambda e,i=index:self.highlight(i))
            widget.bind('<ButtonRelease-1>',lambda e,i=index:self.invoke(i))
        data['indicator']=indicator;data['label_widget']=label
    def add_command(self,**kw):self.add('command',**kw)
    def add_checkbutton(self,**kw):self.add('checkbutton',**kw)
    def add_radiobutton(self,**kw):self.add('radiobutton',**kw)
    def add_cascade(self,**kw):self.add('cascade',**kw)
    def add_separator(self):self.add('separator')
    def index(self,index):return len(self.items)-1 if index=='end' else index
    def type(self,index):return self.items[index]['type']
    def entrycget(self,index,key):
        value=self.items[index].get(key,'')
        return str(value) if key=='menu' else value
    def entryconfigure(self,index,**kw):
        self.items[index].update(kw)
        if 'label' in kw:self.items[index]['label_widget'].configure(text=kw['label'])

    def update_marks(self):
        for item in self.items:
            kind=item['type']
            if kind=='checkbutton':item['indicator'].configure(text='✓' if item['variable'].get() else '')
            if kind=='radiobutton':item['indicator'].configure(text='●' if item['variable'].get()==item['value'] else '')
    def highlight(self,index):
        if index<0 or index>=len(self.items) or self.items[index]['type']=='separator':return
        self.current=index
        for i,row in enumerate(self.rows):
            if self.items[i]['type']=='separator':continue
            color=theme.HOVER if i==index else theme.CARD
            row.configure(bg=color)
            for widget in row.winfo_children():widget.configure(bg=color)
        if self.items[index]['type']=='cascade':self.open_child(index)
        else:
            for item in self.items:
                if item['type']=='cascade':item['menu'].dismiss()
    def navigate(self,step):
        for n in range(1,len(self.items)+1):
            i=(self.current+step*n)%len(self.items)
            if self.items[i]['type']!='separator':self.highlight(i);break
    def select_first(self):self.current=-1;self.navigate(1)
    def open_child(self,index):
        if not 0<=index<len(self.items) or self.items[index]['type']!='cascade':return
        child=self.items[index]['menu']
        for item in self.items:
            if item['type']=='cascade' and item['menu'] is not child:item['menu'].dismiss()
        child.show(self.winfo_rootx()+self.winfo_width()-2,self.rows[index].winfo_rooty())
    def back(self):
        if self.parent_menu:self.dismiss();self.parent_menu.focus_set()
    def show(self,x,y):
        self.update_marks();self.update_idletasks()
        width,height=self.winfo_reqwidth(),self.winfo_reqheight()
        area=display.workarea(x,y)
        if self.parent_menu and x+width>area[2]:x=self.parent_menu.winfo_rootx()-width+2
        x,y=display.clamp(x,y,width,height,area)
        display.place(self,x,y,width,height);self.deiconify();self.lift()
    def tk_popup(self,x,y):
        self.show(x,y);self.grab_set();self.focus_set()
        self.left_down=pointer_button()[0];self.watch_outside()
    def watch_outside(self):
        self.watch_job=None
        if not self.winfo_viewable():return
        down,x,y=pointer_button()
        if down and not self.left_down:
            from types import SimpleNamespace
            self.outside(SimpleNamespace(x_root=x,y_root=y))
        self.left_down=down
        if self.winfo_viewable():self.watch_job=self.after(40,self.watch_outside)
    def outside(self,event):
        def inside(menu):
            if menu.winfo_viewable() and menu.winfo_rootx()<=event.x_root<menu.winfo_rootx()+menu.winfo_width() and menu.winfo_rooty()<=event.y_root<menu.winfo_rooty()+menu.winfo_height():return True
            return any(inside(i['menu']) for i in menu.items if i['type']=='cascade')
        if not inside(self.root_menu()):self.root_menu().dismiss()
    def dismiss(self):
        if self.watch_job is not None:self.after_cancel(self.watch_job);self.watch_job=None
        for item in self.items:
            if item['type']=='cascade':item['menu'].dismiss()
        try:
            if self.grab_current() is self:self.grab_release()
        except tk.TclError:pass
        self.withdraw()
    def destroy(self):
        from lifecycle import widget_tree,detach_widgets
        widgets=widget_tree(self)
        if self.watch_job is not None:self.after_cancel(self.watch_job);self.watch_job=None
        super().destroy()
        self.items.clear();self.rows.clear();self.parent_menu=None
        detach_widgets(widgets)
    def invoke(self,index):
        if not 0<=index<len(self.items):return
        item=self.items[index];kind=item['type']
        if kind=='cascade':self.open_child(index);item['menu'].focus_set();return
        if kind=='separator' or item.get('state')=='disabled':return
        if kind=='checkbutton':item['variable'].set(not item['variable'].get())
        if kind=='radiobutton':item['variable'].set(item['value'])
        self.root_menu().dismiss()
        command=item.get('command')
        if command:command()
