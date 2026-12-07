"""Exercise real receiver buttons, token persistence and application protocol."""
import json,queue,sys,tempfile,time,tkinter as tk,unittest
from pathlib import Path
from tkinter import ttk
from unittest.mock import Mock,patch
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
import receiver
from receiver_settings import Listener

class ReceiverControlTests(unittest.TestCase):
 def test_rotation_disconnect_compact_details_and_icon_actions(self):
  captured={};opener=build_opener(ProxyHandler({}))
  class Backend:
   def check(self):pass
   def focus(self):return 1
   def emit(self,char):pass
  class Tray:
   error=''
   def __init__(self,*args,**kwargs):pass
   def start(self):pass
   def close(self):pass
   def check(self,root):pass
   def minimize(self,root):root.iconify()
  def listener(*args):
   result=Listener(*args);captured['listener']=result;return result
  def descendants(root):return [c for w in root.winfo_children() for c in [w,*descendants(w)]]
  def request(path,token,data=None):
   req=Request(f'http://127.0.0.1:{captured["listener"].port}/{path}',json.dumps({'client_id':'a'*32,**(data or {})}).encode(),{'Authorization':'Bearer '+token})
   with opener.open(req,timeout=3) as response:return json.load(response)
  def loop(root):
   def pump(predicate):
    deadline=time.monotonic()+5
    while not predicate() and time.monotonic()<deadline:root.update();time.sleep(.01)
    self.assertTrue(predicate())
   try:previous=root.clipboard_get()
   except tk.TclError:previous=None
   try:
    pump(lambda:root.winfo_viewable());root.update();widgets=descendants(root)
    buttons={w.tooltip.text:w for w in widgets if isinstance(w,ttk.Button)}
    self.assertNotIn('Connect',buttons)
    self.assertNotIn('Emergency stop',buttons)
    for name in ('Copy token','Refresh token','Show or hide token','Show pairing QR code'):
     self.assertEqual(buttons[name].cget('text'),'');self.assertTrue(buttons[name].cget('image'))
    entry=next(w for w in widgets if isinstance(w,ttk.Entry));token=entry.get()
    self.assertEqual(entry.cget('show'),'•')
    buttons['Show or hide token'].invoke();self.assertEqual(entry.cget('show'),'')
    buttons['Show or hide token'].invoke();self.assertEqual(entry.cget('show'),'•')
    network=buttons['Disconnect the connected sender'];receiver_toggle=buttons['Arm or disarm receiver']
    self.assertEqual(network.cget('text'),'Network: Disconnected')
    self.assertIn('disabled',network.state())
    self.assertEqual(receiver_toggle.cget('text'),'Receiver: Disarmed')
    self.assertEqual(network.winfo_width(),receiver_toggle.winfo_width())
    request('connect',token);pump(lambda:network.cget('text')=='Network: Connected')
    receiver_toggle.invoke();pump(lambda:receiver_toggle.cget('text')=='Receiver: Armed')
    session=request('begin',token)['session']
    request('corrected_key',token,{'session':session,'char':'a','wrong':'x'})
    for char in '  b\n':request('key',token,{'session':session,'char':char})
    labels=[w for w in widgets if isinstance(w,ttk.Label)]
    detail=next(w for w in labels if w.cget('textvariable') and 'Sender IP:' in str(root.getvar(w.cget('textvariable'))))
    pump(lambda:'5 characters' in root.getvar(detail.cget('textvariable')))
    text=root.getvar(detail.cget('textvariable'));self.assertIn('2 words',text);self.assertNotIn('Connected',text);self.assertNotIn('Disconnected',text)
    self.assertLessEqual(detail.master.winfo_height(),110)
    self.assertGreater(buttons['Minimize to tray'].winfo_rootx(),root.winfo_rootx()+root.winfo_width()/2)
    for button in buttons.values():
     if button.winfo_viewable():self.assertLessEqual(button.winfo_rooty()+button.winfo_height(),root.winfo_rooty()+root.winfo_height())
    network.invoke()
    with self.assertRaises(HTTPError):request('heartbeat',token)
    pump(lambda:network.cget('text')=='Network: Disconnected')
    self.assertEqual(receiver_toggle.cget('text'),'Receiver: Armed')
    buttons['Refresh token'].invoke();new_token=entry.get()
    self.assertNotEqual(token,new_token);self.assertEqual(token_file.read_text().strip(),new_token)
    with self.assertRaises(HTTPError):request('connect',token)
    self.assertTrue(request('connect',new_token)['armed'])
    buttons['Copy token'].invoke();self.assertEqual(root.clipboard_get(),new_token)
    pump(lambda:network.cget('text')=='Network: Connected')
    network.invoke();receiver_toggle.invoke()
    pump(lambda:receiver_toggle.cget('text')=='Receiver: Disarmed')
   finally:
    root.clipboard_clear()
    if previous is not None:root.clipboard_append(previous)
    buttons['Quit'].invoke()
  with tempfile.TemporaryDirectory() as directory:
   token_file=Path(directory)/'receiver-token';token_file.write_text('fixture-'+'a'*40)
   with patch('backend.Backend',Backend),patch('tray.Tray',Tray),patch.object(receiver,'token_path',return_value=token_file),patch.object(receiver,'LEASE_SECONDS',30),patch.object(receiver,'Listener',side_effect=listener),patch.object(sys,'argv',['receiver.py','--port','0']),patch.object(tk.Tk,'mainloop',loop):receiver.run_receiver(queue.Queue(),Mock())

if __name__=='__main__':unittest.main()
