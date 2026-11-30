"""Shared desktop styling, explicit clipboard actions and product information."""
import sys
import tkinter as tk
from tkinter import ttk, font
from pathlib import Path
import webbrowser
from button_icons import image as button_image
from brand import LOGO_SMALL

REPOSITORY='https://github.com/indipranisha/GhostKeys'
DEVELOPER='Progressive Prateek (@indipranisha)'

_Button=ttk.Button
_ICON_NAMES={'Start / Resume':'start','Pause':'pause','Stop':'stop','Connect':'connect','Disconnect':'disconnect','Arm':'arm','Arm receiver':'arm','Disarm':'disarm','Quit':'quit','Quit sender':'quit','Quit receiver':'quit','Settings':'settings','About':'about','Copy':'copy','Copy Token':'copy','Cut':'cut','Paste':'paste','Select all':'select_all','Undo':'undo','Clear':'clear','Minimize to tray':'minimize','Check for updates':'update','Save':'save','Cancel':'cancel','Close':'cancel','Open repository':'repository'}

class Button(_Button):
    def __init__(self,master=None,**kwargs):
        tooltip=kwargs.pop('tooltip',None) or kwargs.get('text','')
        icon=kwargs.pop('icon',None)
        if icon:kwargs['image']=button_image(master,icon)
        name=_ICON_NAMES.get(kwargs.get('text'))
        if name and 'image' not in kwargs:
            kwargs['image']=button_image(master,name);kwargs['compound']='left'
        super().__init__(master,**kwargs)
        self.tooltip=ToolTip(self,tooltip)

class ToolTip:
    def __init__(self,widget,text):
        self.widget,self.text=widget,text;self.after_id=None;self.window=None
        widget.bind('<Enter>',self.schedule,add='+');widget.bind('<Leave>',self.hide,add='+')
        widget.bind('<FocusIn>',self.schedule,add='+');widget.bind('<FocusOut>',self.hide,add='+')
        widget.bind('<ButtonPress>',self.hide,add='+');widget.bind('<Destroy>',self.hide,add='+')
    def schedule(self,event=None):
        self.hide()
        if self.widget is not None and self.text:self.after_id=self.widget.after(450,self.show)
    def show(self):
        self.after_id=None
        if self.widget is None or not self.widget.winfo_exists() or not self.widget.winfo_viewable():return
        self.window=tk.Toplevel(self.widget);self.window.wm_overrideredirect(True)
        tk.Label(self.window,text=self.text,background='#18283f',foreground='white',padx=8,pady=5,wraplength=300,justify='left').pack()
        self.window.update_idletasks()
        x=min(self.widget.winfo_rootx()+8,self.widget.winfo_screenwidth()-self.window.winfo_reqwidth()-8)
        y=self.widget.winfo_rooty()+self.widget.winfo_height()+6
        if y+self.window.winfo_reqheight()>self.widget.winfo_screenheight():y=self.widget.winfo_rooty()-self.window.winfo_reqheight()-6
        self.window.geometry(f'+{max(0,x)}+{max(0,y)}')
        self.window.lift()
    def hide(self,event=None):
        if self.after_id:
            try:self.widget.after_cancel(self.after_id)
            except tk.TclError:pass
            self.after_id=None
        if self.window:
            window,self.window=self.window,None
            try:window.destroy()
            except tk.TclError:pass
        if event is not None and event.widget is self.widget and event.type==tk.EventType.Destroy:
            self.widget=None


def theme(root):
    root.configure(background='#f0f5f5')
    root._window_icon=tk.PhotoImage(master=root,data=LOGO_SMALL)
    root.iconphoto(True,root._window_icon)
    def dispose_brand(event):
        if event.widget is not root:return
        for name in ('_window_icon','_brand_logo'):
            photo=getattr(root,name,None)
            if photo is not None and photo.name:
                try:root.tk.call('image','delete',photo.name)
                except tk.TclError:pass
                photo.name=None
            setattr(root,name,None)
    root.bind('<Destroy>',dispose_brand,add='+')
    style=ttk.Style(root);style.theme_use('clam')
    font.nametofont('TkDefaultFont').configure(size=10)
    font.nametofont('TkTextFont').configure(size=10)
    style.configure('.',background='#f0f5f5',foreground='#1c3260')
    style.configure('TFrame',background='#f0f5f5')
    style.configure('Card.TFrame',background='#ffffff')
    style.configure('TLabel',background='#ffffff')
    style.configure('Muted.TLabel',foreground='#697d8a',background='#ffffff')
    style.configure('Title.TLabel',font=('TkDefaultFont',13,'bold'),background='#f0f5f5')
    style.configure('Subtitle.TLabel',foreground='#697d8a',background='#f0f5f5')
    style.configure('Heading.TLabel',font=('TkDefaultFont',10,'bold'),background='#ffffff')
    style.configure('Badge.TLabel',foreground='#166344',font=('TkDefaultFont',10,'bold'),background='#ffffff')
    style.configure('Tag.TLabel',foreground='#166344',background='#e5f4eb',padding=(8,3),font=('TkDefaultFont',10,'bold'))
    style.configure('Inactive.TLabel',foreground='#697d8a',font=('TkDefaultFont',10,'bold'),background='#ffffff')
    style.map('TEntry',fieldbackground=[('readonly','#f7f9fc')])
    style.configure('TButton',padding=(10,5),width=0,background='#e8f1f1',borderwidth=0)
    style.map('TButton',background=[('disabled','#e2e8ec'),('pressed','#c7e1dc'),('active','#d7eae7')],foreground=[('disabled','#52616b'),('!disabled','#1c3260')])
    style.configure('Primary.TButton',background='#087e74',foreground='white')
    style.map('Primary.TButton',background=[('disabled','#e2e8ec'),('pressed','#056359'),('active','#076d64')],foreground=[('disabled','#52616b'),('!disabled','white')])
    style.configure('Danger.TButton',foreground='#a02332',background='#fff0ef')
    style.configure('Compact.TButton',padding=(7,3),font=('TkDefaultFont',9),width=0)
    style.configure('Icon.TButton',padding=(5,4),width=0)
    for name,foreground,background in [('Green','#11633f','#e4f4e9'),('Red','#9d2434','#fdecef'),('Grey','#52616b','#e9eef1')]:
        style.configure(f'Tag.{name}.TLabel',foreground=foreground,background=background,padding=(8,4),font=('TkDefaultFont',10,'bold'))
    style.configure('TEntry',padding=3,fieldbackground='white')
    style.configure('TCheckbutton',background='white',padding=2)
    style.configure('TButton',compound='left')
    style.configure('TNotebook',background='white',borderwidth=0)
    style.configure('TNotebook.Tab',background='#e8f1f1',foreground='#1c3260',padding=(10,5))
    style.map('TNotebook.Tab',background=[('selected','#12a79b')],foreground=[('selected','white')])
    root.minsize(620,400)

def header(root,role,actions):
    bar=ttk.Frame(root,padding=(16,12,16,8));bar.pack(fill='x')
    logo=tk.PhotoImage(master=root,data=LOGO_SMALL).zoom(5,5).subsample(16,16)
    root._brand_logo=logo
    ttk.Label(bar,image=logo,style='Subtitle.TLabel').pack(side='left',padx=(0,10))
    title=ttk.Frame(bar);title.pack(side='left')
    ttk.Label(title,text='GhostKeys',style='Title.TLabel').pack(anchor='w')
    ttk.Label(title,text=role,style='Subtitle.TLabel').pack(anchor='w',pady=(4,0))
    for label,command in reversed(actions):Button(bar,text=label,command=command).pack(side='right',padx=(8,0))

def card(parent,title):
    box=ttk.Frame(parent,style='Card.TFrame',padding=10)
    ttk.Label(box,text=title,style='Heading.TLabel').pack(anchor='w',pady=(0,6))
    return box

def about(root,on_update=None):
    existing=getattr(root,'_about_dialog',None)
    if existing is not None and existing.winfo_exists():
        show_window(existing)
        return existing
    dialog=tk.Toplevel(root);dialog.title('About GhostKeys');dialog.transient(root);dialog.resizable(False,False)
    root._about_dialog=dialog
    box=ttk.Frame(dialog,padding=18,style='Card.TFrame');box.pack(fill='both',expand=True)
    version=Path(__file__).with_name('VERSION').read_text().strip()
    identity=ttk.Frame(box,style='Card.TFrame');identity.pack(fill='x')
    dialog._about_logo=tk.PhotoImage(master=dialog,data=LOGO_SMALL).subsample(2,2)
    ttk.Label(identity,image=dialog._about_logo).pack(side='left',padx=(0,12))
    copy=ttk.Frame(identity,style='Card.TFrame');copy.pack(side='left')
    ttk.Label(copy,text='GhostKeys',style='Heading.TLabel').pack(anchor='w')
    ttk.Label(copy,text=f'Version {version}',style='Muted.TLabel').pack(anchor='w',pady=(4,0))
    def dispose(event):
        if event.widget is not dialog:return
        if getattr(root,'_about_dialog',None) is dialog:root._about_dialog=None
        if dialog._about_logo.name:
            try:dialog.tk.call('image','delete',dialog._about_logo.name)
            except tk.TclError:pass
            dialog._about_logo.name=None
    dialog.bind('<Destroy>',dispose,add='+')
    ttk.Label(box,text='GhostKeys - Send text over SSH. Watch it type.').pack(anchor='w',pady=(12,6))
    ttk.Label(box,text=f'Developer: {DEVELOPER}',style='Muted.TLabel').pack(anchor='w',pady=(0,12))
    actions=ttk.Frame(box,style='Card.TFrame');actions.pack(fill='x')
    Button(actions,text='Open repository',image='',style='Compact.TButton',command=lambda:webbrowser.open(REPOSITORY)).pack(side='left',padx=(0,6))
    if on_update:
        def update():
            dialog.destroy();on_update()
        Button(actions,text='Check for updates',image='',style='Compact.TButton',command=update).pack(side='left')
    Button(box,text='Close',image='',style='Compact.TButton',command=dialog.destroy).pack(anchor='e',pady=(12,0))
    return dialog

def clipboard(widget,action):
    text=isinstance(widget,tk.Text)
    try:
        editable=str(widget.cget('state')) not in ('disabled','readonly')
        if action=='select_all':
            if text:widget.tag_add('sel','1.0','end-1c');widget.mark_set('insert','end-1c')
            else:widget.selection_range(0,'end');widget.icursor('end')
        elif action in ('copy','cut'):
            if text:
                if not widget.tag_ranges('sel'):return
                value=widget.get('sel.first','sel.last')
            else:
                if not widget.selection_present():return
                value=widget.get()[widget.index('sel.first'):widget.index('sel.last')]
            widget.clipboard_clear();widget.clipboard_append(value)
            if action=='cut' and editable:
                if text:widget.delete('sel.first','sel.last')
                else:widget.delete('sel.first','sel.last')
        elif action=='paste' and editable:
            value=widget.clipboard_get()
            if text:
                widget.edit_separator()
                if widget.tag_ranges('sel'):widget.delete('sel.first','sel.last')
                widget.insert('insert',value);widget.edit_separator();widget.see('insert')
            else:
                if widget.selection_present():widget.delete('sel.first','sel.last')
                widget.insert('insert',value)
        elif action=='undo' and editable and text:widget.edit_undo()
        elif action=='clear' and editable:widget.delete('1.0' if text else 0,'end')
    except tk.TclError:pass

def bind_clipboard(widget):
    widget.configure(exportselection=False)
    def invoke(action):
        def callback(event=None):clipboard(widget,action);return 'break'
        return callback
    for letter,action in [('c','copy'),('v','paste'),('x','cut'),('a','select_all')]:
        for modifier in (['Control','Command'] if sys.platform=='darwin' else ['Control']):
            for key in (letter,letter.upper()):widget.bind(f'<{modifier}-{key}>',invoke(action))
    widget.bind('<Shift-Insert>',invoke('paste'));widget.bind('<Control-Insert>',invoke('copy'))
    menu=tk.Menu(widget,tearoff=False)
    for label,action in [('Cut','cut'),('Copy','copy'),('Paste','paste'),('Select all','select_all')]:menu.add_command(label=label,command=invoke(action))
    def popup(event):
        widget.focus_set()
        try:menu.tk_popup(event.x_root,event.y_root)
        finally:menu.grab_release()
        return 'break'
    widget.bind('<Button-3>',popup)
    if sys.platform=='darwin':widget.bind('<Button-2>',popup)

class StatusTag(ttk.Label):
    def __init__(self,parent,**kwargs):
        kwargs.setdefault('style','Tag.Grey.TLabel')
        super().__init__(parent,**kwargs)
    def receiver(self,armed):
        state='Unavailable' if armed is None else ('Armed' if armed else 'Disarmed')
        self.configure(text='Receiver: '+state,style='Tag.'+('Grey' if armed is None else ('Green' if armed else 'Red'))+'.TLabel')

class ConnectionLight(ttk.Frame):
    def __init__(self,parent,peer='SSH'):
        super().__init__(parent,style='Card.TFrame')
        self.label=StatusTag(self,text='SSH: Disconnected',style='Tag.Red.TLabel');self.label.pack(side='left')
    def set(self,connected):
        self.label.configure(text='SSH: '+('Connected' if connected else 'Disconnected'),style='Tag.'+('Green' if connected else 'Red')+'.TLabel')

def show_window(root):
    root.deiconify();root.state('normal');root.lift()
    if sys.platform=='darwin':
        try:
            from AppKit import NSRunningApplication,NSApplicationActivateIgnoringOtherApps
            NSRunningApplication.currentApplication().activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
        except ImportError:pass
    root.focus_force()
