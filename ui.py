"""Shared desktop styling, explicit clipboard actions and product information."""
import sys
import tkinter as tk
from tkinter import ttk, font
from pathlib import Path
import webbrowser

REPOSITORY='https://github.com/indipranisha/ssh-hid-keyboard'
DEVELOPER='Progressive Prateek (@indipranisha)'

def theme(root):
    root.configure(background='#eef2f7')
    style=ttk.Style(root);style.theme_use('clam')
    font.nametofont('TkDefaultFont').configure(size=11)
    font.nametofont('TkTextFont').configure(size=11)
    style.configure('.',background='#eef2f7',foreground='#18283f')
    style.configure('TFrame',background='#eef2f7')
    style.configure('Card.TFrame',background='#ffffff')
    style.configure('TLabel',background='#ffffff')
    style.configure('Muted.TLabel',foreground='#53647c',background='#ffffff')
    style.configure('Title.TLabel',font=('TkDefaultFont',23,'bold'),background='#eef2f7')
    style.configure('Subtitle.TLabel',foreground='#53647c',background='#eef2f7')
    style.configure('Heading.TLabel',font=('TkDefaultFont',13,'bold'),background='#ffffff')
    style.configure('Badge.TLabel',foreground='#166344',font=('TkDefaultFont',14,'bold'),background='#ffffff')
    style.configure('Tag.TLabel',foreground='#166344',background='#e5f4eb',padding=(10,5),font=('TkDefaultFont',11,'bold'))
    style.configure('Inactive.TLabel',foreground='#53647c',font=('TkDefaultFont',14,'bold'),background='#ffffff')
    style.map('TEntry',fieldbackground=[('readonly','#f7f9fc')])
    style.configure('TButton',padding=(10,7),width=0,background='#e8edf5',borderwidth=0)
    style.map('TButton',background=[('active','#d9e4f4')])
    style.configure('Primary.TButton',background='#2359b8',foreground='white')
    style.map('Primary.TButton',background=[('active','#19458f'),('disabled','#8799b5')])
    style.configure('Danger.TButton',foreground='#a02332',background='#fcebed')
    style.configure('TEntry',padding=5,fieldbackground='white')
    style.configure('TCheckbutton',background='white',padding=5)
    root.minsize(720,580)

def header(root,role,actions):
    bar=ttk.Frame(root,padding=(24,18,24,12));bar.pack(fill='x')
    title=ttk.Frame(bar);title.pack(side='left')
    ttk.Label(title,text='SSH HID Keyboard',style='Title.TLabel').pack(anchor='w')
    ttk.Label(title,text=role,style='Subtitle.TLabel').pack(anchor='w',pady=(4,0))
    for label,command in reversed(actions):ttk.Button(bar,text=label,command=command).pack(side='right',padx=(8,0))

def card(parent,title):
    box=ttk.Frame(parent,style='Card.TFrame',padding=16)
    ttk.Label(box,text=title,style='Heading.TLabel').pack(anchor='w',pady=(0,10))
    return box

def about(root):
    dialog=tk.Toplevel(root);dialog.title('About SSH HID Keyboard');dialog.transient(root);dialog.resizable(False,False)
    box=ttk.Frame(dialog,padding=24,style='Card.TFrame');box.pack(fill='both',expand=True)
    version=Path(__file__).with_name('VERSION').read_text().strip()
    ttk.Label(box,text='SSH HID Keyboard',style='Heading.TLabel').pack(anchor='w')
    ttk.Label(box,text=f'Version {version}\n\nDeveloper: {DEVELOPER}\n\nKeyboard input between computers over an SSH connection.',justify='left').pack(anchor='w',pady=14)
    ttk.Label(box,text=REPOSITORY).pack(anchor='w',pady=5)
    ttk.Button(box,text='Open repository',command=lambda:webbrowser.open(REPOSITORY)).pack(anchor='w',pady=5)
    ttk.Button(box,text='Close',command=dialog.destroy).pack(anchor='e',pady=(15,0))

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

class ConnectionLight(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent,style='Card.TFrame')
        self.canvas=tk.Canvas(self,width=16,height=16,highlightthickness=0,background='white')
        self.dot=self.canvas.create_oval(3,3,13,13,fill='#c63232',outline='')
        self.canvas.pack(side='left',padx=(0,5))
        self.label=ttk.Label(self,text='SSH disconnected',style='Muted.TLabel');self.label.pack(side='left')
    def set(self,connected):
        self.canvas.itemconfigure(self.dot,fill='#16834a' if connected else '#c63232')
        self.label.configure(text='SSH connected' if connected else 'SSH disconnected')
