"""Shared desktop styling, explicit clipboard actions and product information."""
import sys
from itertools import count
import tkinter as tk
from tkinter import ttk, font
from pathlib import Path
import webbrowser
from button_icons import image as button_image
from brand import LOGO_SMALL

REPOSITORY='https://github.com/indipranisha/GhostKeys'
DEVELOPER='Prateek Dubey'

TAB_CORNER_RADIUS=6
BUTTON_CORNER_RADIUS=4
_tab_ids=count()
_button_style_ids=count()
_Button=ttk.Button
_ICON_NAMES={'Start / Resume':'start','Pause':'pause','Stop':'stop','Connect':'connect','Disconnect':'disconnect','Arm':'arm','Arm receiver':'arm','Disarm':'disarm','Quit':'quit','Quit sender':'quit','Quit receiver':'quit','Settings':'settings','About':'about','Copy':'copy','Copy Token':'copy','Cut':'cut','Paste':'paste','Select all':'select_all','Undo':'undo','Redo':'redo','Clear':'clear','Minimize to tray':'minimize','Check for updates':'update','Save':'save','Cancel':'cancel','Close':'cancel','Open repository':'repository'}

class Button(_Button):
    def set_update_available(self, available):
        if not hasattr(self,'_update_dot'):
            self._update_dot=tk.Label(self,text='●',foreground='#13864e',background='#e8f1f1',font=('TkDefaultFont',9),borderwidth=0)
            self._update_dot.bind('<Button-1>',lambda event:self.invoke())
        if available:self._update_dot.place(relx=1,x=-2,y=0,anchor='ne')
        else:self._update_dot.place_forget()

    def __init__(self,master=None,**kwargs):
        tooltip=kwargs.pop('tooltip',None) or kwargs.get('text','')
        icon=kwargs.pop('icon',None)
        icon_size=kwargs.pop('icon_size',None)
        if icon_size is not None:
            inset=max(0,(24-icon_size+1)//2)
            kwargs.setdefault('padding',(10+inset,5+inset))
        corner_radius=kwargs.pop('corner_radius',BUTTON_CORNER_RADIUS)
        if icon:
            kwargs['image']=button_image(master,icon,icon_size);kwargs.setdefault('compound','left')
        name=_ICON_NAMES.get(kwargs.get('text'))
        if name and 'image' not in kwargs:
            kwargs['image']=button_image(master,name,icon_size);kwargs['compound']='left'
        super().__init__(master,**kwargs)
        self.configure(style=rounded_button_style(self.master,str(self.cget('style') or 'TButton'),corner_radius))
        self.tooltip=ToolTip(self,tooltip)

def rounded_button_style(parent,base_style,radius=BUTTON_CORNER_RADIUS):
    """Retain ttk button behavior and palette with the requested corner radius."""
    import base64
    from io import BytesIO
    from PIL import Image,ImageDraw
    owner=parent.winfo_toplevel();style=ttk.Style(parent)
    try:backdrop=parent.cget('background')
    except tk.TclError:backdrop=style.lookup(parent.cget('style') or parent.winfo_class(),'background')
    backdrop=backdrop or '#f0f5f5'
    cache=getattr(owner,'_rounded_button_styles',None)
    if cache is None:
        cache={};owner._rounded_button_styles=cache
        def dispose(event):
            if event.widget is not owner:return
            for _,photos in cache.values():
                for photo in photos:
                    if photo.name:
                        try:owner.tk.call('image','delete',photo.name)
                        except tk.TclError:pass
                        photo.name=None
            cache.clear()
        owner.bind('<Destroy>',dispose,add='+')
    key=(base_style,backdrop,radius)
    if key in cache:return cache[key][0]
    name='RoundedButton'+str(next(_button_style_ids))+'.'+base_style
    element=name+'.face';photos=[]
    def rgba(color):return tuple(channel//257 for channel in parent.winfo_rgb(color))+(255,)
    # Keep the oval's 20 px endcaps intact; only its centre may stretch.
    width,height,border=(64,44,20) if radius>=12 else (32,28,8)
    scale=4
    for state in ((),('active',),('pressed',),('disabled',),('selected',)):
        image=Image.new('RGBA',(width*scale,height*scale),rgba(backdrop));draw=ImageDraw.Draw(image)
        draw.rounded_rectangle((0,0,width*scale-1,height*scale-1),radius=radius*scale,
                               fill=rgba(style.lookup(base_style,'background',state)))
        data=BytesIO();image.resize((width,height),Image.Resampling.LANCZOS).save(data,format='PNG')
        photos.append(tk.PhotoImage(master=owner,data=base64.b64encode(data.getvalue())))
    style.element_create(element,'image',photos[0],('disabled',photos[3]),('pressed',photos[2]),('selected',photos[4]),('active',photos[1]),border=border,padding=0,width=0,height=0,sticky='nswe')
    style.layout(name,[(element,{'sticky':'nswe','children':[
        ('Button.focus',{'sticky':'nswe','children':[
            ('Button.padding',{'sticky':'nswe','children':[
                ('Button.label',{'sticky':'nswe'})]})]})]})])
    style.configure(name,focuscolor=style.lookup(base_style,'foreground'))
    cache[key]=(name,photos)
    return name

class ToolTip:
    """Mouse-hover help; native on macOS/Windows, plain Tk elsewhere."""
    def __init__(self,widget,text):
        self.widget,self.text=widget,text
        self.after_id=self.native_after_id=self.dismiss_after_id=None
        self.window=self.native=None
        self._native_failed=False
        widget.bind('<Enter>',self.schedule,add='+');widget.bind('<Leave>',self.hide,add='+')
        widget.bind('<ButtonPress>',self.hide,add='+');widget.bind('<Unmap>',self.hide,add='+')
        widget.bind('<Destroy>',self.hide,add='+')
        widget.bind('<Map>',self.queue_native,add='+');widget.bind('<Configure>',self.queue_native,add='+')
        self.queue_native()
    def queue_native(self,event=None):
        if self.widget is not None and self.native_after_id is None and sys.platform in ('darwin','win32'):
            self.native_after_id=self.widget.after_idle(self.native_idle)
    def native_idle(self):
        self.native_after_id=None
        self.refresh_native()
    def refresh_native(self):
        if self.widget is None or self._native_failed or not self.widget.winfo_viewable():return False
        try:
            if self.native is None:
                from native_tooltip import create_tooltip
                self.native=create_tooltip(self.widget,self.text)
            return bool(self.native and self.native.update())
        except Exception:
            if self.native:
                self.native.close();self.native=None
            self._native_failed=True
            return False
    def schedule(self,event=None):
        if self.widget is None or not self.text:return
        if self.refresh_native():
            if self.window:self.hide()
            return
        self.hide()
        self.after_id=self.widget.after(600,self.show)
    def show(self):
        self.after_id=None
        if self.widget is None or not self.widget.winfo_exists() or not self.widget.winfo_viewable():return
        if self.refresh_native():return
        tip=self.window=tk.Toplevel(self.widget);tip.withdraw();tip.wm_overrideredirect(True)
        options=dict(text=self.text,font='TkTooltipFont',relief='solid',borderwidth=1,
                     padx=4,pady=2,wraplength=320,justify='left',takefocus=False)
        # These are semantic OS colors; on X11, Label uses Tk/X resource defaults.
        if sys.platform=='win32':options.update(background='SystemInfoBackground',foreground='SystemInfoText')
        elif sys.platform=='darwin':options.update(background='SystemWindowBackgroundColor',foreground='SystemLabelColor')
        tk.Label(tip,**options).pack()
        tip.update_idletasks()
        x=min(self.widget.winfo_rootx()+8,self.widget.winfo_screenwidth()-tip.winfo_reqwidth()-8)
        y=self.widget.winfo_rooty()+self.widget.winfo_height()+4
        if y+tip.winfo_reqheight()>self.widget.winfo_screenheight():y=self.widget.winfo_rooty()-tip.winfo_reqheight()-4
        tip.geometry(f'+{max(0,x)}+{max(0,y)}');tip.deiconify()
        self.dismiss_after_id=self.widget.after(5000,self.hide)
    def hide(self,event=None):
        destroying=event is not None and event.widget is self.widget and event.type==tk.EventType.Destroy
        names=['after_id','dismiss_after_id']+(['native_after_id'] if destroying else [])
        for name in names:
            callback=getattr(self,name)
            if callback and self.widget is not None:
                try:self.widget.after_cancel(callback)
                except tk.TclError:pass
            setattr(self,name,None)
        if self.window:
            window,self.window=self.window,None
            try:window.destroy()
            except tk.TclError:pass
        if self.native:
            if destroying:self.native.close();self.native=None
            else:self.native.hide()
        if destroying:self.widget=None


def logo_photo(master,size):
    """Keep the mark unchanged; add a soft shadow at 10% opacity behind it."""
    import base64
    from io import BytesIO
    from PIL import Image, ImageFilter
    image=Image.open(BytesIO(base64.b64decode(LOGO_SMALL))).convert('RGBA')
    mark=max(1,round(size*.84))
    image=image.resize((mark,mark),Image.Resampling.LANCZOS)
    padded=Image.new('RGBA',(size,size));padded.alpha_composite(image,((size-mark)//2,(size-mark)//2));image=padded
    alpha=image.getchannel('A').filter(ImageFilter.GaussianBlur(max(1,size*.035)))
    alpha=alpha.point(lambda value:round(value*.10))
    shadow=Image.new('RGBA',image.size,(15,23,42,0));shadow.putalpha(alpha)
    canvas=Image.new('RGBA',image.size)
    canvas.alpha_composite(shadow,(0,max(1,round(size*.025))))
    canvas.alpha_composite(image)
    data=BytesIO();canvas.save(data,format='PNG')
    return tk.PhotoImage(master=master,data=base64.b64encode(data.getvalue()))

class RoundedNotebook(ttk.Notebook):
    """Rounded tabs with native ttk selection, focus and keyboard behavior."""
    def __init__(self,parent,**kwargs):
        from PIL import Image,ImageDraw
        from io import BytesIO
        import base64
        style=ttk.Style(parent)
        name='Rounded'+str(next(_tab_ids))+'.TNotebook'
        element=name+'.pill'
        self.photos=[]
        for color in ('#e8f1f1','#d7eae7','#087e74'):
            image=Image.new('RGBA',(128,128));draw=ImageDraw.Draw(image)
            draw.rounded_rectangle((4,4,123,123),radius=TAB_CORNER_RADIUS*4,fill=color)
            data=BytesIO();image.resize((32,32),Image.Resampling.LANCZOS).save(data,format='PNG')
            self.photos.append(tk.PhotoImage(master=parent,data=base64.b64encode(data.getvalue())))
        style.element_create(element,'image',self.photos[0],('selected',self.photos[2]),('active',self.photos[1]),border=12,padding=0,sticky='nswe')
        style.layout(name,[('Notebook.client',{'sticky':'nswe'})])
        style.configure(name,background='white',borderwidth=0,bordercolor='white',lightcolor='white',darkcolor='white',tabmargins=(0,0,0,8))
        style.layout(name+'.Tab',[(element,{'sticky':'nswe','children':[
            ('Notebook.padding',{'sticky':'nswe','children':[
                ('Notebook.focus',{'sticky':'nswe','children':[
                    ('Notebook.label',{'sticky':''})]})]})]})])
        style.configure(name+'.Tab',padding=(14,7),background='white',foreground='#1c3260',font=('TkDefaultFont',10),focuscolor='#1c3260')
        style.map(name+'.Tab',foreground=[('selected','white'),('!selected','#1c3260')],padding=[('selected',(14,7)),('!selected',(14,7))],expand=[('selected',(0,0,0,0)),('!selected',(0,0,0,0))],focuscolor=[('selected','white')])
        super().__init__(parent,style=name,**kwargs)
        self.enable_traversal()
        def dispose(event):
            if event.widget is not self:return
            for photo in self.photos:
                if photo.name:
                    try:self.tk.call('image','delete',photo.name)
                    except tk.TclError:pass
                    photo.name=None
        self.bind('<Destroy>',dispose,add='+')


def theme(root):
    root.configure(background='#f0f5f5')
    root._window_icon=tk.PhotoImage(master=root,data=LOGO_SMALL)
    root.iconphoto(True,root._window_icon)
    if sys.platform=='darwin' and isinstance(root,tk.Tk):
        root.tk.createcommand('::tk::mac::ReopenApplication',lambda:show_window(root))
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
    style.configure('Details.TLabel',foreground='#697d8a',background='#ffffff',font=('TkDefaultFont',9))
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
        key=f'Status.{name}.TButton'
        style.configure(key,foreground=foreground,background=background,padding=(12,8),font=('TkDefaultFont',10,'bold'))
        style.map(key,foreground=[('disabled',foreground),('!disabled',foreground)],
                  background=[('disabled',background),('pressed',background),('active',background)])
    for name,foreground,background in [('Green','#11633f','#e4f4e9'),('Red','#9d2434','#fdecef'),('Grey','#52616b','#e9eef1')]:
        style.configure(f'Tag.{name}.TLabel',foreground=foreground,background=background,padding=(8,4),font=('TkDefaultFont',10,'bold'))
    style.configure('TEntry',padding=3,fieldbackground='white')
    style.configure('TCheckbutton',background='white',padding=2)
    style.configure('TButton',compound='left')
    style.configure('TNotebook',background='white',borderwidth=0)
    style.configure('TNotebook.Tab',background='#e8f1f1',foreground='#1c3260',padding=(10,5))
    style.map('TNotebook.Tab',background=[('selected','#12a79b')],foreground=[('selected','white')])
    root.minsize(620,400)

def header(root,role,actions,logo_size=40):
    root._ghostkeys_role=role.split('|')[0].strip().lower()
    bar=ttk.Frame(root,padding=(16,12,16,8));bar.pack(fill='x')
    logo=logo_photo(root,logo_size)
    root._brand_logo=logo
    ttk.Label(bar,image=logo,style='Subtitle.TLabel').pack(side='left',padx=(0,10))
    title=ttk.Frame(bar);title.pack(side='left')
    ttk.Label(title,text='GhostKeys',style='Title.TLabel').pack(anchor='w')
    ttk.Label(title,text=role,style='Subtitle.TLabel').pack(anchor='w',pady=(4,0))
    for label,command in reversed(actions):
        button=Button(bar,text='',icon=_ICON_NAMES.get(label,'about'),tooltip=label,command=command);button.icon_only=True;button.pack(side='right',padx=(8,0))
        if label=='Help':button.configure(text='?',image='');button.tooltip.text='Help'
        if label=='About':
            from update_check import attach
            attach(root,button)

def card(parent,title):
    box=ttk.Frame(parent,style='Card.TFrame',padding=10)
    ttk.Label(box,text=title,style='Heading.TLabel').pack(anchor='w',pady=(0,6))
    return box

def hide_native_dialog_controls(dialog):
    """Keep the movable Mac title bar, with app-owned cancel/close actions only."""
    if sys.platform!='darwin':return
    from AppKit import NSApplication,NSWindowCloseButton,NSWindowMiniaturizeButton,NSWindowZoomButton
    def hide(event=None):
        if event is not None and event.widget is not dialog:return
        dialog.winfo_id()
        window=next((w for w in NSApplication.sharedApplication().windows() if str(w.title())==dialog.title()),None)
        if window is not None:
            for kind in (NSWindowCloseButton,NSWindowMiniaturizeButton,NSWindowZoomButton):
                button=window.standardWindowButton_(kind)
                if button is not None:button.setHidden_(True)
    dialog.bind('<Map>',hide,add='+')
    hide()


def about(root,on_update=None):
    existing=getattr(root,'_about_dialog',None)
    if existing is not None and existing.winfo_exists():
        show_window(existing)
        return existing
    dialog=tk.Toplevel(root);dialog.withdraw();dialog.title('About GhostKeys');dialog.transient(root);dialog.resizable(False,False)
    root._about_dialog=dialog
    box=ttk.Frame(dialog,padding=18,style='Card.TFrame');box.pack(fill='both',expand=True)
    version=Path(__file__).with_name('VERSION').read_text().strip()
    identity=ttk.Frame(box,style='Card.TFrame');identity.pack(fill='x')
    dialog._about_logo=logo_photo(dialog,64)
    ttk.Label(identity,image=dialog._about_logo).pack(side='left',padx=(0,12))
    Button(identity,text='',icon='cancel',icon_size=14,padding=(8,4),tooltip='Close About',command=dialog.destroy).pack(side='right',anchor='n')
    copy=ttk.Frame(identity,style='Card.TFrame');copy.pack(side='left')
    ttk.Label(copy,text='GhostKeys',style='Heading.TLabel').pack(anchor='w')
    ttk.Label(copy,text=f'{getattr(root,"_ghostkeys_role","application").title()} | v{version}',style='Muted.TLabel').pack(anchor='w',pady=(4,0))
    def dispose(event):
        if event.widget is not dialog:return
        if getattr(root,'_about_dialog',None) is dialog:root._about_dialog=None
        if dialog._about_logo.name:
            try:dialog.tk.call('image','delete',dialog._about_logo.name)
            except tk.TclError:pass
            dialog._about_logo.name=None
    dialog.bind('<Destroy>',dispose,add='+')
    ttk.Label(box,text='GhostKeys - Sent text remotely. Effortlessly!').pack(anchor='w',pady=(12,6))
    credit=ttk.Frame(box,style='Card.TFrame');credit.pack(anchor='w',pady=(0,12))
    ttk.Label(credit,text='Created with ❤️ by ',style='Muted.TLabel').pack(side='left')
    author=ttk.Label(credit,text='Prateek Dubey',foreground='#1A9E8F',cursor='hand2');author.pack(side='left')
    author.bind('<Button-1>',lambda event:webbrowser.open('http://prateekdubey.in'))
    linkedin=ttk.Label(box,text='Developer on LinkedIn',foreground='#087e74',cursor='hand2');linkedin.pack(anchor='w',pady=(0,10))
    linkedin.bind('<Button-1>',lambda event:webbrowser.open('https://www.linkedin.com/in/progressiveprateek/'))
    status=getattr(root,'_update_status',None)
    if status is not None:ttk.Label(box,textvariable=status,style='Muted.TLabel',wraplength=430).pack(anchor='w',pady=(0,10))
    actions=ttk.Frame(box,style='Card.TFrame');actions.pack(fill='x')
    Button(actions,text='Open repository',image='',style='Compact.TButton',command=lambda:webbrowser.open(REPOSITORY)).pack(side='left',padx=(0,6))
    if on_update:
        def update():
            dialog.destroy();on_update()
        Button(actions,text='Check for updates',image='',style='Compact.TButton',command=update).pack(side='left')
    dialog.bind('<Escape>',lambda event:(dialog.destroy(),'break')[1])
    dialog.update_idletasks()
    hide_native_dialog_controls(dialog)
    show_window(dialog)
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
                if not widget.tag_ranges('sel'):
                    if action=='cut':return
                    value=widget.get('1.0','end-1c')
                else:value=widget.get('sel.first','sel.last')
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
        elif action=='redo' and editable and text:widget.edit_redo()
        elif action=='clear' and editable:
            if text:widget.edit_separator()
            widget.delete('1.0' if text else 0,'end')
            if text:widget.edit_separator()
    except tk.TclError:pass

def bind_clipboard(widget):
    widget.configure(exportselection=False)
    def invoke(action):
        def callback(event=None):clipboard(widget,action);return 'break'
        return callback
    for letter,action in [('c','copy'),('v','paste'),('x','cut'),('a','select_all')]:
        for modifier in (['Control','Command'] if sys.platform=='darwin' else ['Control']):
            for key in (letter,letter.upper()):widget.bind(f'<{modifier}-{key}>',invoke(action))
    if isinstance(widget,tk.Text):
        for modifier in (['Control','Command'] if sys.platform=='darwin' else ['Control']):
            widget.bind(f'<{modifier}-z>',invoke('undo'))
            widget.bind(f'<{modifier}-Shift-Z>',invoke('redo'))
        widget.bind('<Control-y>',invoke('redo'))
    widget.bind('<Shift-Insert>',invoke('paste'));widget.bind('<Control-Insert>',invoke('copy'))
    menu=tk.Menu(widget,tearoff=False)
    for label,action in [('Cut','cut'),('Copy','copy'),('Paste','paste'),('Select all','select_all')]+([('Undo','undo'),('Redo','redo'),('Clear','clear')] if isinstance(widget,tk.Text) else []):menu.add_command(label=label,command=invoke(action))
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

class StatusToggle(Button):
    """Connection and receiver state with an action appropriate to the current state."""
    def __init__(self,parent,kind,command):
        self.kind=kind
        tooltip=('Disconnect the connected sender' if getattr(parent.winfo_toplevel(),'_ghostkeys_role','')=='receiver' else 'Connect or disconnect from the receiver') if kind=='Network' else 'Arm or disarm receiver'
        super().__init__(parent,text='',tooltip=tooltip,command=command,style='Status.Red.TButton',corner_radius=20)
        self.set(False)
    def set(self,active,enabled=True):
        if getattr(self,'_last_state',None)==(active,enabled):return
        self._last_state=(active,enabled)
        state=('Connected' if active else 'Disconnected') if self.kind=='Network' else ('Unavailable' if active is None else 'Armed' if active else 'Disarmed')
        icon=('network_connected' if active else 'disconnect') if self.kind=='Network' else ('unavailable' if active is None else 'arm' if active else 'disarm')
        color='Grey' if active is None else 'Green' if active else 'Red'
        self.configure(text=f'{self.kind}: {state}',image=button_image(self,icon),compound='left',
                       style=rounded_button_style(self.master,f'Status.{color}.TButton',20))
        self.state(['!disabled'] if enabled else ['disabled'])

def show_window(root):
    root.deiconify();root.state('normal');root.lift()
    if sys.platform=='darwin':
        try:
            from AppKit import NSRunningApplication,NSApplicationActivateIgnoringOtherApps
            NSRunningApplication.currentApplication().activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
        except ImportError:pass
    root.focus_force()


class ToggleSwitch(ttk.Checkbutton):
    """A rounded switch retaining ttk variable, disabled and keyboard semantics."""
    def __init__(self,parent,**kwargs):
        from PIL import Image,ImageDraw,ImageFont,ImageTk
        style=ttk.Style(parent);name='Switch'+str(next(_tab_ids))+'.TCheckbutton'
        self._switch_images=[]
        for on,disabled in ((False,False),(True,False),(False,True),(True,True)):
            image=Image.new('RGBA',(240,104));draw=ImageDraw.Draw(image)
            color=('#9bbcb5' if on else '#d9dfe2') if disabled else ('#087e74' if on else '#75838d')
            draw.rounded_rectangle((0,8,239,95),radius=44,fill=color)
            x=152 if on else 12;draw.ellipse((x,20,x+71,91),fill='#ffffff')
            draw.text((28 if on else 102,28),'ON' if on else 'OFF',font=ImageFont.load_default(size=36),fill='#ffffff')
            self._switch_images.append(ImageTk.PhotoImage(image.resize((60,26),Image.Resampling.LANCZOS),master=parent))
        element=name+'.track'
        style.element_create(element,'image',self._switch_images[0],('disabled','selected',self._switch_images[3]),('disabled',self._switch_images[2]),('selected',self._switch_images[1]),sticky='w')
        style.layout(name,[( 'Checkbutton.padding',{'sticky':'nswe','children':[(element,{'side':'left','sticky':'w'}),('Checkbutton.focus',{'side':'left','sticky':'w','children':[('Checkbutton.label',{'sticky':'w'})]})]})])
        style.configure(name,background='white',padding=(0,2),foreground='#1c3260')
        style.map(name,foreground=[('disabled','#697d8a')])
        super().__init__(parent,style=name,**kwargs)
        self.tooltip=ToolTip(self,kwargs.get('text',''))

class RoundedChoice(ttk.Radiobutton):
    def __init__(self,parent,**kwargs):
        super().__init__(parent,style=rounded_button_style(parent,'BatchMode.Toolbutton',6),**kwargs)
        self.tooltip=ToolTip(self,kwargs.get('text',''))

class SelectableDetails(tk.Text):
    """Read-only details with native selection, Copy and Select All."""
    def __init__(self,parent,variable,**kwargs):
        super().__init__(parent,height=kwargs.pop('height',4),width=1,wrap='word',borderwidth=0,highlightthickness=0,
                         background='white',foreground='#697d8a',font=('TkDefaultFont',9),padx=0,pady=0,**kwargs)
        self.variable=variable;self._resize_after=None;self._trace=variable.trace_add('write',self.refresh)
        self.bind('<Configure>',self.queue_resize,add='+')
        bind_clipboard(self);self.refresh()
        self.bind('<Destroy>',self.dispose,add='+')
    def refresh(self,*args):
        value=self.variable.get()
        if self.get('1.0','end-1c')==value:return
        self.configure(state='normal');self.delete('1.0','end');self.insert('1.0',value);self.configure(state='disabled');self.queue_resize()
    def queue_resize(self,event=None):
        if self._resize_after is None:self._resize_after=self.after_idle(self.fit_lines)
    def fit_lines(self):
        self._resize_after=None
        if not self.winfo_ismapped():return
        lines=self.count('1.0','end','displaylines')
        height=min(12,max(1,lines[0] if lines else 1))
        if int(self.cget('height'))!=height:self.configure(height=height)
    def dispose(self,event):
        if event.widget is self:
            self.variable.trace_remove('write',self._trace)
            if self._resize_after:self.after_cancel(self._resize_after);self._resize_after=None

class StatusMessage(ttk.Frame):
    def __init__(self,parent,variable):
        super().__init__(parent)
        Button(self,text='',icon='copy',icon_size=14,padding=(10,5),tooltip='Copy complete status or error',command=lambda:copy_value(self,variable.get())).pack(side='right',padx=(6,0))
        label=ttk.Label(self,textvariable=variable,style='Subtitle.TLabel',wraplength=350,justify='left')
        label.pack(side='left',fill='x',expand=True)
        def wrap(event):
            width=max(80,event.width)
            if int(label.cget('wraplength'))!=width:label.configure(wraplength=width)
        label.bind('<Configure>',wrap)

def copy_value(widget,value):
    widget.clipboard_clear();widget.clipboard_append(value)
