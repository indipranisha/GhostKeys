"""Shared desktop diagnostics, protected profiles, offline help and opt-in metrics.
No network operation is performed by importing this module.
"""
import json
import os
import re
import secrets
import threading
import uuid
from pathlib import Path

ERRORS = {
 'GK-NET-1001': ('Connection unreachable','Check the receiver address, Wi-Fi, VPN local-network rules and SSH port. Test SSH separately before changing credentials.'),
 'GK-AUTH-1002': ('SSH authentication failed','Verify the SSH username and password or key for this destination. Do not share secrets in screenshots.'),
 'GK-NET-1003': ('Forwarding refused','Start the receiver on its configured port. The SSH service must allow forwarding to that loopback port. Do not enable unrestricted forwarding.'),
 'GK-PORT-1004': ('Local port occupied','Stop the other sender or select an unused Local Port. The Receiver Port is a separate destination setting.'),
 'GK-TOKEN-1005': ('Receiver token rejected','Copy the current receiver token privately, save the sender settings, and reconnect. Refreshing a token invalidates old clients.'),
 'GK-FOCUS-1006': ('Typing destination unavailable','Select a disposable editable field. Grant the platform typing permission and check focus before resuming.'),
 'GK-BATCH-1007': ('Uncertain typing acknowledgement','Stop and compare the destination with the acknowledged highlight. Never automatically resend an uncertain batch.'),
 'GK-UPDATE-1008': ('Update blocked','Disconnect and stop typing. Preserve local edits and verify the checkout role. Never discard local changes to force an update.'),
 'GK-STORE-1009': ('Protected storage unavailable','Unlock the OS credential store or install its supported backend. GhostKeys will not save secrets as plaintext.'),
 'GK-INPUT-1010': ('Invalid settings','Use an IPv4 receiver address. Check whole-number limits: WPM 1–800, batch 2–128, ports 1–65535. Saved preferences are not replaced until Save.'),
 'GK-PROFILE-1011': ('Connection profile unavailable','Use a unique alias. Unlock protected storage, then retry. Removing a profile removes its saved secrets, not an operating-system account.'),
 'GK-SESSION-1012': ('Typing session already active','Stop or disconnect the sender before starting another send. Do not create a second session or replay text.'),
 'GK-SESSION-1013': ('Typing session ended','Stop and inspect the last acknowledged text. Reconnect, reselect the target and arm before explicitly starting a new session.'),
 'GK-INTERNAL-1099': ('Unexpected application error','Stop typing, copy the redacted diagnostic code, and report the platform and reproduction steps. Do not include tokens or text to send.')
}

def error_code(message):
    matched=re.search(r'GK-[A-Z]+-\d{4}',str(message))
    if matched and matched.group() in ERRORS:return matched.group()
    s=str(message).lower()
    rules=[('GK-SESSION-1012',('already active','another sender','unfinished batch')),
           ('GK-SESSION-1013',('session ended','sender expired','session expired')),
           ('GK-PORT-1004',('address already in use','errno 48','errno 98')),
           ('GK-NET-1003',('forwarding','administratively prohibited','open channel')),
           ('GK-AUTH-1002',('authentication','bad password','permission denied')),
           ('GK-TOKEN-1005',('token','unauthorized')),
           ('GK-FOCUS-1006',('focus','accessibility','editable field')),
           ('GK-BATCH-1007',('ambiguous','acknowledgement','acknowledgment')),
           ('GK-UPDATE-1008',('checkout','local changes','update blocked')),
           ('GK-STORE-1009',('keyring','credential store','keychain')),
           ('GK-NET-1001',('timed out','timeout','no route','connection refused','unreachable','connection lost')),
           ('GK-INPUT-1010',('must be','invalid','whole number','required','ipv4'))]
    return next((code for code,words in rules if any(w in s for w in words)),'GK-INTERNAL-1099')

def diagnostic(message,code=None):
    code=code or error_code(message)
    title,action=ERRORS.get(code,ERRORS['GK-INTERNAL-1099'])
    # A diagnostic deliberately excludes the original exception, which may contain
    # a token, endpoint, clipboard content or third-party response body.
    return f'{code} · {title}. {action}'

class ProfileStore:
    """UUID-keyed metadata + OS keyring. No fallback to plaintext secrets."""
    ALLOWED={'host','ssh_port','local_port','receiver_port','username','key_file',
             'pairing_ip','ssh_username','auto_disarm_minutes','relay_url'}
    def __init__(self,role,directory=None,keyring_backend=None):
        self.role=role
        base=Path(os.environ.get('APPDATA',Path.home()/'.config'))/'ssh-hid-keyboard'
        self.path=Path(directory or base)/f'{role}-profiles.json'
        self.backend=keyring_backend
    @property
    def vault(self):
        if self.backend is None:
            import keyring
            self.backend=keyring
        return self.backend
    def all(self):
        if not self.path.exists():return []
        data=json.loads(self.path.read_text())
        if not isinstance(data,list) or len(data)>50:raise ValueError('Invalid profile storage')
        for item in data:
            uuid.UUID(item['id'])
            if not isinstance(item['alias'],str) or not isinstance(item['values'],dict):raise ValueError('Invalid profile')
        return data
    def _write(self,items):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        temporary=self.path.with_suffix('.tmp')
        fd=os.open(temporary,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
        with os.fdopen(fd,'w') as f:json.dump(items,f,indent=2)
        os.chmod(temporary,0o600);os.replace(temporary,self.path)
    def secret(self,identifier):
        uuid.UUID(identifier)
        value=self.vault.get_password('GhostKeys named '+self.role,identifier)
        if value is None:raise ValueError('Profile secret unavailable')
        return json.loads(value)
    def save(self,alias,values,private,identifier=None):
        alias=alias.strip()
        if not 1<=len(alias)<=60 or any(ord(c)<32 for c in alias):raise ValueError('Alias must be 1–60 printable characters')
        items=self.all()
        if any(p['alias'].casefold()==alias.casefold() and p['id']!=identifier for p in items):raise ValueError('Alias already exists')
        if identifier is not None and not any(p['id']==identifier for p in items):raise ValueError('Unknown profile')
        if identifier is None and len(items)>=50:raise ValueError('At most 50 profiles')
        identifier=identifier or str(uuid.uuid4());uuid.UUID(identifier)
        clean={k:v for k,v in values.items() if k in self.ALLOWED}
        account='GhostKeys named '+self.role
        previous=self.vault.get_password(account,identifier)
        self.vault.set_password(account,identifier,json.dumps({k:v for k,v in private.items() if k in ('password','token')}))
        updated=[p for p in items if p['id']!=identifier]+[{'id':identifier,'alias':alias,'values':clean}]
        try:self._write(updated)
        except Exception:
            if previous is None:self.vault.delete_password(account,identifier)
            else:self.vault.set_password(account,identifier,previous)
            raise
        return identifier
    def delete(self,identifier):
        items=self.all()
        if not any(p['id']==identifier for p in items):raise ValueError('Unknown profile')
        # Delete the protected secret first. If this fails, retain the visible entry.
        self.vault.delete_password('GhostKeys named '+self.role,identifier)
        self._write([p for p in items if p['id']!=identifier])

SHORTCUTS=[('Settings',','),('About','i'),('Help','Shift-H'),('Quit','q'),
 ('Connect','k'),('Disconnect','Shift-K'),('Arm','r'),('Disarm','Shift-R'),
 ('Cut','x'),('Copy','c'),('Paste','v'),('Select all','a'),('Undo','z'),('Redo','Shift-Z'),('Clear','Shift-BackSpace'),
 ('Timing','1'),('Humanise','2'),('Batch','3'),('Start / Resume','Return'),('Pause','p'),('Stop','period')]

HELP = [
 ('Start here','Install the Sender on the machine containing your text, and the Receiver on the typing destination. Both must be running. Use a trusted reachable network. Keep tokens private. Desktop SSH is provided by the OS; Android Receiver includes its own SSH service. iOS Receiver uses its documented relay and keyboard extension, not an unrestricted system keyboard.'),
 ('Connect and pair','Start the receiver and its SSH service. Copy its current IP, SSH port, receiver port, SSH username and token to Sender Settings, or scan a supported pairing QR. Enter the SSH password privately. Confirm the host-key fingerprint against the destination. A connected indicator changes only after acknowledgement.'),
 ('Safe typing','Open a blank disposable field, arm the receiver, paste text in the sender, choose the countdown, then Start. Green highlighting is acknowledged text. Pause retains the cursor; Resume continues that session. Stop or Disarm interrupts playback. After a lost acknowledgement inspect the destination before restarting; do not replay blindly.'),
 ('Timing, Humanise and Batch','WPM uses five characters per word. Timing controls speed 1–800 WPM and countdown in milliseconds. Humanise controls pauses and corrected mistakes. Interval 0 disables pauses. Batch size defaults to 16 and accepts 2–128. The receiver applies pacing and Humanise without a network round trip per character. Older receivers advertising only the earlier feature remain capped at 64. Humanise values are retained when their editing controls are disabled in Batch mode.'),
 ('Named connection profiles','Open Settings → Profiles. A profile alias identifies a saved connection; it does not create an OS account. Save stores endpoints and usernames as metadata and supported secrets in protected storage. Selection fills a draft. Desktop and Sender Settings Save applies it; Android Receiver asks for explicit Apply after its services are stopped. Cancel leaves active settings unchanged. Reveal shows app-stored secrets; a receiver cannot recover system passwords or turn a password hash into plaintext. Delete removes the named copy, not a server account or separately saved active credentials.'),
 ('Text editing and counters','Cut, Copy, Paste, Select all, Undo, Redo and Clear operate on the editor. Editing is blocked while playback owns a snapshot. Counts describe the editor, while transfer statistics describe acknowledged output. A correction backspace is not counted as final source text. Compare line breaks, repeated spaces and Unicode as well as word counts.'),
 ('Permissions and platform limits','macOS Receiver needs Accessibility permission for its installed application/runtime. Linux typing depends on the supported session/backend; Wayland may require its documented input permissions. Windows secure desktops are restricted. Android requires selecting GhostKeys Keyboard and local-network access where requested. iOS Keyboard requires Full Access for its relay; secure fields and apps can reject third-party keyboards. Network mode is not a firmware USB HID device.'),
 ('Troubleshooting workflow','First check reachability and IP, then the SSH port, login, forwarding destination, token and finally the typing permission/focus. A successful SSH login does not prove the receiver HTTP port is running. A VPN, client-isolated hotspot or stale IP can block local traffic. Address already in use refers to the sender local port; stop duplicate applications before changing server settings.'),
 ('Privacy and diagnostics','Usage metrics are opt-in and best-effort. Offline collection must not delay typing or display analytics errors. Typed text, clipboard, passwords, tokens, host addresses and raw exception messages are excluded. Copy a diagnostic code rather than secrets. Never publish a QR/token or disable host-key verification to troubleshoot.'),
 ('Updates and testing','Save editor text, stop and disconnect before an update. Keep local source changes; do not discard them to force an update. Test exact text, pause/resume, Stop, Disarm, reconnect and profile persistence on each affected platform. This local candidate is unpublished; the coordinated GitHub release remains pending cross-platform validation.')
]

def available_shortcuts(root):
    actions=getattr(root,'_ghostkeys_shortcut_actions',None)
    return [(label,key) for label,key in SHORTCUTS if actions is None or label in actions]

def help_dialog(root):
    import tkinter as tk
    from tkinter import ttk
    from ui import show_window,Button,bind_clipboard,hide_native_dialog_controls
    existing=getattr(root,'_help_dialog',None)
    if existing is not None and existing.winfo_exists():show_window(existing);return existing
    win=tk.Toplevel(root);root._help_dialog=win;win.title('GhostKeys Help');win.geometry('800x560');win.transient(root);win.configure(background='#f0f5f5')
    bar=ttk.Frame(win,padding=12);bar.pack(fill='x')
    ttk.Label(bar,text='GhostKeys Help',style='Title.TLabel').pack(side='left')
    Button(bar,text='Close',command=win.destroy).pack(side='right')
    ttk.Label(win,text='Find a workflow or diagnostic code',style='Muted.TLabel').pack(anchor='w',padx=12,pady=(0,3))
    query=tk.StringVar();entry=ttk.Entry(win,textvariable=query);entry.pack(fill='x',padx=12,pady=(0,8));bind_clipboard(entry)
    body=ttk.Frame(win,style='Card.TFrame');body.pack(fill='both',expand=True,padx=12,pady=(0,12))
    listing=tk.Listbox(body,width=27,exportselection=False,background='white',foreground='#1c3260',selectbackground='#dff4ec',selectforeground='#1c3260',relief='flat',highlightthickness=0,font=('TkDefaultFont',10));listing.pack(side='left',fill='y')
    text=tk.Text(body,wrap='word',padx=14,pady=10,background='white',foreground='#1c3260',relief='flat',borderwidth=0,highlightthickness=0,font=('TkDefaultFont',11),spacing1=3,spacing3=6);text.pack(side='left',fill='both',expand=True);bind_clipboard(text)
    import sys
    mod='Command' if sys.platform=='darwin' else 'Ctrl'
    content=HELP+[('Keyboard shortcuts','\n'.join(f'{mod}+{key}: {label}' for label,key in available_shortcuts(root))+'\nEscape: cancel dialog without saving; main Sender: Stop. Shortcuts do not operate through an open modal dialog.')]+[(code+' '+title,action) for code,(title,action) in ERRORS.items()]
    visible=[]
    def select(event=None):
        if not listing.curselection():return
        title,paragraph=visible[listing.curselection()[0]]
        text.configure(state='normal');text.delete('1.0','end');text.insert('1.0',title+'\n\n'+paragraph);text.configure(state='disabled')
    def search(*args):
        visible[:]=[(a,b) for a,b in content if query.get().casefold() in (a+' '+b).casefold()]
        listing.delete(0,'end')
        for a,b in visible:listing.insert('end',a.split(' ',1)[0] if a.startswith('GK-') else a)
        if visible:listing.selection_set(0);select()
        else:text.configure(state='normal');text.delete('1.0','end');text.insert('1.0','No matching topic.');text.configure(state='disabled')
    listing.bind('<<ListboxSelect>>',select);query.trace_add('write',search);search()
    win.bind('<Escape>',lambda e:(win.destroy(),'break')[1]);hide_native_dialog_controls(win);entry.focus_set();return win

def bind_shortcuts(root,actions):
    import sys
    from tkinter import messagebox
    from ui import clipboard
    root._ghostkeys_shortcut_actions=frozenset(actions)
    modifier='Command' if sys.platform=='darwin' else 'Control'
    tag='GhostKeysShortcuts'+str(root)
    editing={'Cut':'cut','Copy':'copy','Paste':'paste','Select all':'select_all','Undo':'undo','Redo':'redo','Clear':'clear'}
    for label,key in SHORTCUTS:
        if label not in actions:continue
        key=key.replace(',','comma')
        def invoke(event,action=actions[label],label=label):
            if root.grab_current() is not None or event.widget.winfo_toplevel()!=root:return
            try:
                # Run before class bindings to avoid double Undo or Ctrl+K deleting
                # editor text. Clipboard commands respect the currently focused field.
                focused=root.focus_get()
                if label in editing and focused is not None and focused.winfo_class() in ('Text','Entry','TEntry','TSpinbox','Spinbox'):
                    clipboard(focused,editing[label])
                else:action()
            except Exception as error:messagebox.showerror('GhostKeys',diagnostic(error),parent=root)
            return 'break'
        parts=key.split('-');sequence='-'.join([modifier,*parts[:-1],'KeyPress',parts[-1]])
        root.bind_class(tag,f'<{sequence}>',invoke)
    def install(widget):
        tags=list(widget.bindtags())
        if tag not in tags:widget.bindtags((tag,*tags))
        for child in widget.winfo_children():install(child)
    install(root)


def profile_dialog(parent,role,fields,secret_keys=('password','token'),store=None):
    """Choose loads draft only; outer Settings Save applies a profile."""
    import tkinter as tk
    from tkinter import ttk,messagebox
    from ui import Button,ToggleSwitch,bind_clipboard,RoundedNotebook,hide_native_dialog_controls
    store=store or ProfileStore(role)
    win=tk.Toplevel(parent);win.title('Named connection profiles');win.transient(parent);win.geometry('580x580')
    panel=ttk.Frame(win,padding=14,style='Card.TFrame');panel.pack(fill='both',expand=True)
    heading=ttk.Frame(panel,style='Card.TFrame');heading.pack(fill='x',pady=(0,10))
    ttk.Label(heading,text='Connection profiles',style='Heading.TLabel').pack(side='left')
    Button(heading,text='',icon='cancel',tooltip='Close profiles',style='Danger.TButton',command=win.destroy).pack(side='right')
    ttk.Label(panel,text='Saved profiles',style='Muted.TLabel').pack(anchor='w',pady=(0,3))
    aliases=ttk.Combobox(panel,state='readonly');aliases.pack(fill='x')
    alias=tk.StringVar();ttk.Label(panel,text='Profile alias',style='Muted.TLabel').pack(anchor='w',pady=(10,2));ttk.Entry(panel,textvariable=alias).pack(fill='x')
    selected=[None];records=[]
    secret_drafts={k:tk.StringVar(value=fields[k].get()) for k in secret_keys if k in fields}
    tabs=RoundedNotebook(panel);tabs.pack(fill='both',expand=True,pady=8)
    public_page=ttk.Frame(tabs,padding=8,style='Card.TFrame');private_page=ttk.Frame(tabs,padding=8,style='Card.TFrame')
    tabs.add(public_page,text='Connection');tabs.add(private_page,text='Protected secrets')
    public_drafts={k:tk.StringVar(value=v.get()) for k,v in fields.items() if k in ProfileStore.ALLOWED}
    for row,(key,var) in enumerate(public_drafts.items()):
        ttk.Label(public_page,text={'host':'Receiver IP','ssh_port':'SSH Port','local_port':'Local Port','receiver_port':'Receiver Port','username':'SSH Username','ssh_username':'SSH Username','pairing_ip':'QR pairing IPv4','key_file':'Private key file','auto_disarm_minutes':'Auto-disarm minutes'}.get(key,key.replace('_',' ').title()),style='Muted.TLabel').grid(row=row,column=0,sticky='w',padx=(0,12),pady=5)
        entry=ttk.Entry(public_page,textvariable=var);entry.grid(row=row,column=1,sticky='ew',pady=5);bind_clipboard(entry)
    public_page.columnconfigure(1,weight=1)
    entries=[]
    for key,var in secret_drafts.items():
        ttk.Label(private_page,text=key.title(),style='Muted.TLabel').pack(anchor='w',pady=(6,2))
        entry=ttk.Entry(private_page,textvariable=var,show='*');entry.pack(fill='x');bind_clipboard(entry);entries.append(entry)
    reveal=tk.BooleanVar()
    ToggleSwitch(private_page,text='Show protected app secrets',variable=reveal,command=lambda:[e.configure(show='' if reveal.get() else '*') for e in entries]).pack(anchor='w',pady=8)
    ttk.Label(panel,text='Select loads a draft. Save in Settings applies it.\nOnly app-stored secrets can be shown. The receiver cannot recover system account passwords or password hashes as plaintext.',wraplength=540,style='Muted.TLabel').pack(anchor='w')
    def refresh():
        records[:]=store.all();aliases['values']=[p['alias'] for p in records]
    def failure(error):messagebox.showerror('Profiles',diagnostic(error,'GK-PROFILE-1011'),parent=win)
    def choose(event=None):
        try:
            record=records[aliases.current()];private=store.secret(record['id'])
            selected[0]=record['id'];alias.set(record['alias'])
            for key,value in record['values'].items():
                if key in fields:fields[key].set(str(value))
                if key in public_drafts:public_drafts[key].set(str(value))
            for key,var in secret_drafts.items():var.set(private.get(key,''));fields[key].set(var.get())
        except Exception as e:failure(e)
    aliases.bind('<<ComboboxSelected>>',choose)
    def save():
        try:
            values={k:v.get() for k,v in public_drafts.items()}
            private={k:v.get() for k,v in secret_drafts.items()}
            selected[0]=store.save(alias.get(),values,private,selected[0]);refresh()
            aliases.current(next(i for i,p in enumerate(records) if p['id']==selected[0]))
            for k,v in {**values,**private}.items():fields[k].set(v)
        except Exception as e:failure(e)
    def remove():
        if not selected[0]:return
        if not messagebox.askyesno('Delete profile','Delete this saved profile and its protected app secrets?',parent=win):return
        try:store.delete(selected[0]);selected[0]=None;alias.set('');aliases.set('');refresh()
        except Exception as e:failure(e)
    def new():selected[0]=None;alias.set('');aliases.set('')
    def done():
        for k,v in {**public_drafts,**secret_drafts}.items():fields[k].set(v.get())
        win.destroy()
    actions=ttk.Frame(panel,style='Card.TFrame');actions.pack(fill='x',pady=12)
    for label,command in [('New',new),('Save profile',save),('Delete',remove),('Use draft',done)]:Button(actions,text=label,command=command).pack(side='left',padx=4)
    try:refresh()
    except Exception as e:failure(e)
    win.update_idletasks();win.geometry(f'580x{max(440,win.winfo_reqheight())}');hide_native_dialog_controls(win)
    win.bind('<Escape>',lambda e:(win.destroy(),'break')[1]);win.grab_set()
    win.bind('<Destroy>',lambda e:parent.grab_set() if e.widget is win and parent.winfo_exists() else None,add='+')
    return win
