"""Profile drafts and command routing without active connections or real secrets."""
import tempfile,time,tkinter as tk,unittest
from tkinter import ttk
from unittest.mock import patch
from app_support import bind_shortcuts,profile_dialog,ProfileStore
from test_app_support import Vault
from ui import theme,Button
class ProfileDraftTests(unittest.TestCase):
 def setUp(self):
  self.root=tk.Tk();self.root.withdraw();theme(self.root);self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
 def tearDown(self):self.root.destroy()
 def children(self,w):
  for c in w.winfo_children():yield c;yield from self.children(c)
 def test_choosing_profile_changes_draft_only_and_delete_uses_vault(self):
  # A transient picker cannot map while its parent is withdrawn on native Tk.
  self.root.deiconify();self.root.update()
  store=ProfileStore('sender',self.temp.name,Vault());key=store.save('Test',{'host':'192.0.2.4','username':'draft-user'},{'token':'fixture-token','password':'fixture-pass'})
  fields={k:tk.StringVar(value=v) for k,v in {'host':'192.0.2.3','username':'original','token':'old','password':'old'}.items()}
  active={k:v.get() for k,v in fields.items()}
  win=profile_dialog(self.root,'sender',fields,store=store);self.root.update()
  combo=next(w for w in self.children(win) if isinstance(w,ttk.Combobox))
  # Native macOS mapping is asynchronous on shared CI desktops. Send a user event only after mapping.
  deadline=time.monotonic()+10
  while not combo.winfo_viewable() and time.monotonic()<deadline:
   self.root.update();time.sleep(.01)
  self.assertTrue(combo.winfo_viewable(),'Profile picker was not mapped')
  combo.current(0);combo.event_generate('<<ComboboxSelected>>',when='tail');self.root.update()
  self.assertEqual(fields['username'].get(),'draft-user');self.assertEqual(fields['token'].get(),'fixture-token')
  self.assertEqual(active['username'],'original')
  win.event_generate('<Escape>');self.root.update()
  self.assertEqual(active['username'],'original');self.assertEqual(store.secret(key)['password'],'fixture-pass')
 def test_help_search_and_single_window(self):
  from app_support import help_dialog
  win=help_dialog(self.root);self.assertIs(help_dialog(self.root),win);self.assertEqual(win.cget('background'),'#f0f5f5')
  search=next(w for w in self.children(win) if isinstance(w,ttk.Entry));search.insert(0,'GK-PORT-1004');self.root.update()
  listing=next(w for w in self.children(win) if isinstance(w,tk.Listbox));self.assertEqual(listing.size(),1)
  self.assertEqual(listing.cget('background'),'white')
  text=next(w for w in self.children(win) if isinstance(w,tk.Text));self.assertEqual(text.cget('foreground'),'#1c3260')
  self.assertIn('GK-PORT-1004',listing.get(0));win.destroy()
 def test_secret_reveal_uses_toggle_and_draft_can_be_edited(self):
  fields={'username':tk.StringVar(value='hid'),'token':tk.StringVar(value='test-token')}
  win=profile_dialog(self.root,'receiver',fields,('token',),ProfileStore('receiver',self.temp.name,Vault()));self.root.update()
  from ui import ToggleSwitch
  toggle=next(w for w in self.children(win) if isinstance(w,ToggleSwitch));toggle.invoke()
  secrets=[w for w in self.children(win) if isinstance(w,ttk.Entry) and w.get()=='test-token']
  self.assertEqual(secrets[0].cget('show'),'')
  public=next(w for w in self.children(win) if isinstance(w,ttk.Entry) and w.get()=='hid');public.delete(0,'end');public.insert(0,'edited')
  next(w for w in self.children(win) if isinstance(w,Button) and w.cget('text')=='Use draft').invoke()
  self.assertEqual(fields['username'].get(),'edited')
class ShortcutTests(unittest.TestCase):
 def test_routing_precedes_widget_class_and_respects_modal(self):
  class Root:
   modal=None;focus=None
   def __str__(self):return '.fixture'
   def bind_class(self,tag,key,callback):self.callbacks[key]=callback
   def bindtags(self,value=None):
    if value:self.tags=value
    return self.tags
   def winfo_children(self):return []
   def grab_current(self):return self.modal
   def focus_get(self):return self.focus
   def winfo_toplevel(self):return self
  root=Root();root.callbacks={};root.tags=('.fixture','Tk','all');calls=[]
  bind_shortcuts(root,{'Connect':lambda:calls.append('connect'),'Copy':lambda:calls.append('copy'),'Humanise':lambda:calls.append('tab')})
  modifier='Command' if __import__('sys').platform=='darwin' else 'Control'
  event=type('Event',(),{'widget':root})()
  callback=root.callbacks[f'<{modifier}-KeyPress-k>'];self.assertEqual(callback(event),'break');self.assertEqual(calls,['connect'])
  self.assertIn(f'<{modifier}-KeyPress-2>',root.callbacks)
  self.assertNotIn(f'<{modifier}-2>',root.callbacks)
  self.assertTrue(root.tags[0].startswith('GhostKeysShortcuts'))
  root.modal=object();self.assertIsNone(callback(event));self.assertEqual(calls,['connect'])
if __name__=='__main__':unittest.main()
