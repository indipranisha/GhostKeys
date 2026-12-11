"""Terminal-only configuration, optional OS services and safe source updates."""
import getpass
import copy
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import subprocess
import sys
import tempfile
import urllib.request
from .common import settings, normalize

DEFAULTS = dict(host='', username='', ssh_port=22, receiver_port=8765, local_port=0,
                key_file='', wpm=100, countdown=3000, frequency=0, pause_min=1000,
                pause_max=2000, random_pauses=False, mistakes=False, mistake_rate=2,
                typing_mode='batch', batch_size=16)
MAX_TEXT_BYTES = 4 * 1024 * 1024

def validate(config):
    c = {**DEFAULTS, **config}
    if set(config) - set(DEFAULTS):
        raise ValueError('Invalid settings key')
    for k in ('ssh_port', 'receiver_port', 'local_port', 'countdown', 'frequency',
              'pause_min', 'pause_max', 'mistake_rate', 'batch_size', 'wpm'):
        if type(c[k]) is not int:
            raise ValueError('Settings must use whole numbers')
    if not (1 <= c['ssh_port'] <= 65535 and 1 <= c['receiver_port'] <= 65535 and 0 <= c['local_port'] <= 65535):
        raise ValueError('Invalid port; only Local Port permits 0 for automatic allocation')
    settings(c['wpm'], c['frequency'], c['pause_min']/1000, c['pause_max']/1000)
    if not 0 <= c['countdown'] <= 30000 or not 0 <= c['mistake_rate'] <= 100 or not 2 <= c['batch_size'] <= 128:
        raise ValueError('Invalid countdown, mistake rate or batch size')
    if c['typing_mode'] not in ('char', 'batch') or any(type(c[k]) is not bool for k in ('mistakes','random_pauses')):
        raise ValueError('Invalid mode or switch')
    for k in ('host', 'username', 'key_file'):
        if not isinstance(c[k], str) or len(c[k]) > 1024 or any(ord(x) < 32 or ord(x) == 127 for x in c[k]):
            raise ValueError('Invalid destination setting')
    return c

def private_write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, name = tempfile.mkstemp(prefix='.'+path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(text.encode('utf-8') if isinstance(text,str) else text); f.flush(); os.fsync(f.fileno())
        os.chmod(name, 0o600)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)

def read_text(path):
    with Path(path).open('rb') as f:
        data = f.read(MAX_TEXT_BYTES+1)
    if len(data) > MAX_TEXT_BYTES:
        raise ValueError('Text exceeds the 4 MiB editor limit')
    return normalize(data.decode('utf-8'))

def checked_text(text):
    if len(text.encode('utf-8')) > MAX_TEXT_BYTES:
        raise ValueError('Text exceeds the 4 MiB editor limit')
    return normalize(text)

def alias_name(value):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,59}', value):
        raise ValueError('Alias must be 1–60 letters, digits, dot, underscore or hyphen')
    return value

class Store:
    def __init__(self, role, directory=None):
        self.role = role
        base = Path(os.environ.get('APPDATA', Path.home()/'.config'))/'ghostkeys-cli'
        self.directory = Path(directory) if directory else base/role
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        if os.name != 'nt' and self.directory.stat().st_mode & 0o077:
            raise ValueError('Config directory must be private (chmod 700), not a shared directory')
        self.path = self.directory/(role+'-profiles.json')
        self.data = {'selected':'default','profiles':{'default':{'settings':DEFAULTS.copy(),'secret_accounts':[]}}}
        if self.path.exists():
            if self.path.stat().st_size > 131072:
                raise ValueError('Invalid profile storage')
            self.data = json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(self.data,dict) or not isinstance(self.data.get('profiles'),dict) or not 1 <= len(self.data['profiles']) <= 50:
                raise ValueError('Invalid profile storage')
            for alias,item in self.data['profiles'].items():
                alias_name(alias); validate(item['settings'])
                if not isinstance(item.get('secret_accounts',[]),list):raise ValueError('Invalid profile storage')
            if self.data['selected'] not in self.data['profiles']:raise ValueError('Invalid selected profile')
    @property
    def selected(self):return self.data['selected']
    def profile(self, alias=None):
        alias=alias or self.selected
        if alias not in self.data['profiles']:raise ValueError('Unknown profile')
        return validate(self.data['profiles'][alias]['settings'])
    def write(self):private_write(self.path,json.dumps(self.data,indent=2)+'\n')
    def save(self, config, alias=None):
        alias = alias_name(alias or self.selected)
        c = validate(config)
        if any(existing.casefold()==alias.casefold() and existing!=alias for existing in self.data['profiles']):raise ValueError('Alias already exists')
        if alias not in self.data['profiles'] and len(self.data['profiles'])>=50:raise ValueError('At most 50 profiles')
        accounts=self.data['profiles'].get(alias,{}).get('secret_accounts',[])
        previous=copy.deepcopy(self.data)
        self.data['profiles'][alias]={'settings':c,'secret_accounts':accounts}
        try:self.write()
        except Exception:self.data=previous;raise
    def select(self, alias):
        if alias not in self.data['profiles']:raise ValueError('Unknown profile')
        previous=self.data['selected'];self.data['selected']=alias
        try:self.write()
        except Exception:self.data['selected']=previous;raise
    @staticmethod
    def vault():
        import keyring
        backend=keyring.get_keyring()
        # No unencrypted third-party/fallback credential stores.
        if not backend.__class__.__module__.startswith(('keyring.backends.macOS','keyring.backends.Windows','keyring.backends.SecretService','keyring.backends.kwallet','keyring.backends.libsecret')):
            raise ValueError('Protected keyring backend unavailable; use prompts or environment variables')
        return backend
    def account(self, config, alias=None):
        endpoint=json.dumps([config['host'],config['ssh_port'],config['username']],separators=(',',':'))
        return (alias or self.selected)+':'+hashlib.sha256(endpoint.encode()).hexdigest()
    def remembered(self, config, alias=None):
        account=self.account(config,alias)
        if account not in self.data['profiles'][alias or self.selected].get('secret_accounts',[]):return {}
        raw=self.vault().get_password('GhostKeys CLI '+self.role,account)
        return json.loads(raw) if raw else {}
    def remember(self, config, password, token, alias=None):
        alias=alias or self.selected;account=self.account(config,alias);vault=self.vault()
        previous=vault.get_password('GhostKeys CLI '+self.role,account)
        vault.set_password('GhostKeys CLI '+self.role,account,json.dumps({'password':password,'token':token}))
        accounts=self.data['profiles'][alias].setdefault('secret_accounts',[])
        added=account not in accounts
        if added:accounts.append(account)
        try:self.write()
        except Exception:
            if added:accounts.remove(account)
            if previous is None:vault.delete_password('GhostKeys CLI '+self.role,account)
            else:vault.set_password('GhostKeys CLI '+self.role,account,previous)
            raise
    def forget(self, alias=None):
        item=self.data['profiles'][alias or self.selected]
        for account in list(item.get('secret_accounts',[])):
            vault=self.vault()
            if vault.get_password('GhostKeys CLI '+self.role,account) is not None:vault.delete_password('GhostKeys CLI '+self.role,account)
        item['secret_accounts']=[];self.write()
    def delete(self, alias):
        if alias not in self.data['profiles']:raise ValueError('Unknown profile')
        if len(self.data['profiles'])==1:raise ValueError('Keep at least one profile')
        self.forget(alias);del self.data['profiles'][alias]
        if self.selected==alias:self.data['selected']=next(iter(self.data['profiles']))
        self.write()
    def token_path(self):return self.directory/('receiver-token-'+alias_name(self.selected))
    def token(self):
        p=self.token_path()
        if p.exists():
            if p.stat().st_size>1024:raise ValueError('Invalid token file size')
            if os.name!='nt' and p.stat().st_mode & 0o077:raise ValueError('Token file must be private (chmod 600)')
            value=p.read_text(encoding='utf-8').strip()
            if not re.fullmatch(r'[A-Za-z0-9_-]{32,256}',value):raise ValueError('Invalid token file')
            return value
        value=secrets.token_urlsafe(32);private_write(p,value+'\n');return value
    def rotate(self):
        value=secrets.token_urlsafe(32);private_write(self.token_path(),value+'\n');return value

def clipboard_get():
    import pyperclip
    return checked_text(pyperclip.paste())

def clipboard_set(text):
    import pyperclip
    pyperclip.copy(text)

def pairing(ip, username, token):
    try:ip=str(ipaddress.IPv4Address(ip))
    except ValueError:raise ValueError('Invalid IPv4 pairing address; use manual hostname/IPv6 SSH settings') from None
    if not username or len(username)>128 or any(ord(c)<32 for c in username):raise ValueError('SSH username required')
    if not isinstance(token,str) or not 32 <= len(token) <= 256:raise ValueError('Invalid pairing token')
    return {'type':'ghostkeys-ssh','version':1,'ip':ip,'username':username,'token':token}

def read_pairing(path):
    path=Path(path)
    if path.stat().st_size>8*1024*1024:raise ValueError('Pairing file too large')
    if path.suffix.lower()=='.json':data=json.loads(path.read_text(encoding='utf-8'))
    else:
        from PIL import Image
        from pyzbar.pyzbar import decode
        image=Image.open(path)
        if image.width*image.height>16_000_000:raise ValueError('Pairing image is too large')
        codes=decode(image)
        if len(codes)!=1:raise ValueError('Expected one pairing QR')
        data=json.loads(codes[0].data.decode())
    if not isinstance(data,dict) or data.get('type')!='ghostkeys-ssh' or data.get('version')!=1:raise ValueError('Invalid pairing QR format')
    return pairing(data.get('ip'),data.get('username'),data.get('token'))

def export_pairing(payload, output=None, qr=False):
    text=json.dumps(payload,separators=(',',':'))
    if qr:
        import qrcode
        code=qrcode.QRCode(border=2);code.add_data(text);code.make(fit=True)
        if output:
            import io
            data=io.BytesIO();code.make_image().save(data,format='PNG')
            p=Path(output);private_write(p,data.getvalue())
        else:code.print_ascii(invert=True)
    elif output:private_write(output,text+'\n')
    else:print(text)

def update_check(role):
    try:
        root=Path(__file__).resolve().parent.parent
        top=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
        if Path(top).resolve()!=root:raise ValueError('Not a source checkout')
        req=urllib.request.Request('https://api.github.com/repos/indipranisha/GhostKeys/commits/cli-'+role,headers={'User-Agent':'GhostKeys-CLI','Accept':'application/vnd.github+json'})
        with urllib.request.urlopen(req,timeout=3) as f:remote=json.load(f)['sha']
        local=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
        return {'update_available':local!=remote,'latest_commit':remote}
    except Exception:return {'update_available':None,'reason':'Offline, rate limited, branch unavailable, or not a source checkout'}

def update_source(role):
    root=Path(__file__).resolve().parent.parent
    def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
    if Path(git('rev-parse','--show-toplevel')).resolve()!=root or git('branch','--show-current')!='cli-'+role:
        raise ValueError('Update checkout has the wrong role; use the CLI source branch')
    if git('remote','get-url','origin') not in ('https://github.com/indipranisha/GhostKeys.git','git@github.com:indipranisha/GhostKeys.git'):
        raise ValueError('Update source must be the official GhostKeys repository')
    if git('status','--porcelain'):raise ValueError('Source checkout has local changes; update blocked without overwriting anything')
    git('fetch','origin','refs/heads/cli-'+role)
    subprocess.run(['git','merge-base','--is-ancestor','HEAD','FETCH_HEAD'],cwd=root,check=True,capture_output=True)
    git('merge','--ff-only','FETCH_HEAD')
    return {'updated_to':git('rev-parse','HEAD'),'next':'Reinstall with python -m pip install -e . and restart the CLI'}

def print_json(value):print(json.dumps(value,ensure_ascii=False,sort_keys=True),flush=True)

def assignments(values):
    result={}
    for item in values:
        k,sep,v=item.partition('=')
        if not sep or k not in DEFAULTS:raise ValueError('Expected a known setting=value')
        base=DEFAULTS[k]
        if isinstance(base,bool):
            if v.lower() not in ('true','false','on','off'):raise ValueError('Switch must be on/off or true/false')
            v=v.lower() in ('true','on')
        elif isinstance(base,int):v=int(v)
        result[k]=v
    return result


def split_command(line):
    if os.name == 'nt':
        lexer=shlex.shlex(line,posix=True);lexer.escape='';lexer.whitespace_split=True;lexer.commenters=''
        return list(lexer)
    return shlex.split(line)
