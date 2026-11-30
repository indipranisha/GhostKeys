"""Sender UI behavior with real Tk and a fake authenticated receiver."""
import queue
import threading
import time
import tkinter as tk
import unittest
from unittest.mock import patch
from connection import DEFAULTS
from linux_sender import Sender
from common import STATUS_TIMEOUT_SECONDS

class SenderControlTests(unittest.TestCase):
 def setUp(self):
  try:self.root=tk.Tk();self.root.withdraw()
  except tk.TclError as error:raise unittest.SkipTest(str(error))
  with patch('linux_sender.secrets_for',return_value=('','')),patch('linux_sender.load_config',return_value=DEFAULTS.copy()):self.app=Sender(self.root)
  class Client:
   def __init__(self):self.calls=[];self.armed=False;self.revision=0
   def request(self,path,data=None):
    self.calls.append(path)
    if path=='arm':self.armed=True;self.revision+=1
    elif path=='disarm':self.armed=False;self.revision+=1
    return {'armed':self.armed,'state_revision':self.revision,'bytes':0,'port':8765,'ip':'127.0.0.1','version':'fixture'}
  self.client=Client();self.app.client=self.client
 def tearDown(self):
  self.app.quit.set();self.app.playback.stopped.set()
  self.app.monitor_thread.join(timeout=4)
  self.assertFalse(self.app.monitor_thread.is_alive())
  if getattr(self.app,'poll_after',None):
   try:self.root.after_cancel(self.app.poll_after)
   except tk.TclError:pass
  try:self.root.destroy()
  except tk.TclError:pass
  # Destroyed Tk object cycles must be collected by their owning thread.
  self.app=None;self.root=None
  __import__('gc').collect()
 def pump(self,predicate):
  deadline=time.monotonic()+2
  while not predicate() and time.monotonic()<deadline:self.root.update();time.sleep(.01)
  self.assertTrue(predicate())
 def test_remote_arm_disarm_and_stale_heartbeat(self):
  self.app.remote_control('arm');self.pump(lambda:self.app.receiver_armed is True)
  self.assertEqual(self.client.calls[0],'arm')
  self.app.events.put(('receiver_state',(self.client,False,0)));self.app.poll();self.assertTrue(self.app.receiver_armed)
  self.app.remote_control('disarm');self.pump(lambda:self.app.receiver_armed is False)
  self.assertTrue(self.app.playback.stopped.is_set());self.assertIn('disarm',self.client.calls)
 def test_reconnect_blocked_during_cleanup(self):
  self.app.client=None;self.app.disconnecting=True
  self.app.connect();self.assertFalse(self.app.connecting)
 def test_quit_closes_authenticated_connection(self):
  completed=threading.Event()
  class Tunnel:
   def close(self):completed.set()
  self.app.tunnel=Tunnel();self.app.close()
  self.assertTrue(completed.wait(1));self.assertIn('disconnect',self.client.calls)
  self.assertTrue(self.app.quit.is_set())
  self.pump(lambda:self.app.closed)
 def test_live_highlight_follows_acknowledged_unicode_text(self):
  sample='a🙂  b\nc'
  self.app.text.insert('1.0',sample);self.app.prepare_progress(sample)
  self.app.highlight('sending',1,2)
  self.assertEqual(self.app.text.get(*self.app.text.tag_ranges('current')),'🙂')
  self.app.highlight('sent',1,2)
  self.assertEqual(self.app.text.get(*self.app.text.tag_ranges('sent')),'a🙂')
  self.app.highlight('sending',5,6)
  self.assertEqual(self.app.text.get(*self.app.text.tag_ranges('current')),'\n')

 def test_silent_receiver_clears_connected_and_armed(self):
  self.app.receiver_armed=True;self.app.receiver_state.set('Receiver: Armed')
  self.app.health.seen(time.monotonic()-STATUS_TIMEOUT_SECONDS)
  self.app.poll()
  self.assertIsNone(self.app.client);self.assertIsNone(self.app.receiver_armed)
  self.assertEqual(self.app.receiver_state.get(),'Receiver: Unavailable')
  self.assertEqual(self.app.ssh_light.label.cget('text'),'SSH: Disconnected')
  self.assertNotIn('Disconnected',self.app.connection.get())

 def test_delayed_and_previous_connection_heartbeats_cannot_revive_status(self):
  self.app.active_config=DEFAULTS.copy()
  info=self.client.request('heartbeat');info['armed']=True
  old=object()
  self.app.events.put(('heartbeat',(old,time.monotonic(),info)))
  self.app.poll();self.assertIsNone(self.app.receiver_armed)
  self.app.events.put(('heartbeat',(self.client,time.monotonic()-STATUS_TIMEOUT_SECONDS,info)))
  self.app.poll();self.assertIsNone(self.app.client)
  self.app.events.put(('heartbeat',(self.client,time.monotonic(),info)))
  self.app.poll();self.assertIsNone(self.app.receiver_armed)

 def test_fresh_heartbeat_updates_arm_and_green_light(self):
  info=self.client.request('heartbeat');info['armed']=True;info['state_revision']=2
  self.app.events.put(('heartbeat',(self.client,time.monotonic(),info)))
  self.app.poll()
  self.assertTrue(self.app.receiver_armed);self.assertTrue(self.app.health.fresh(time.monotonic()))
  self.assertEqual(self.app.ssh_light.label.cget('text'),'SSH: Connected')
  self.assertIn('Transferred:',self.app.connection.get())

 def test_monitor_polls_live_application_then_detects_quit(self):
  times=[];dead=threading.Event();client=self.client;request=client.request
  def heartbeat(path,data=None):
   if path=='heartbeat':
    times.append(time.monotonic())
    if dead.is_set():raise ConnectionRefusedError('Receiver application quit')
   return request(path,data)
  client.request=heartbeat;self.app.active_config=DEFAULTS.copy()
  self.app.health.seen(time.monotonic())
  self.pump(lambda:self.app.health.last_seen is not None and bool(times) and self.app.connection.get().endswith('vfixture'))
  dead.set();self.pump(lambda:self.app.client is None)
  self.assertGreaterEqual(len(times),2)
  self.assertLess(times[1]-times[0],1.8)
  self.assertEqual(self.app.ssh_light.label.cget('text'),'SSH: Disconnected')

 def test_transfer_totals_ignore_stale_peers_and_old_heartbeats(self):
  current={'words':2,'characters':8,'bytes':11}
  self.app.events.put(('transfer',(self.client,current)));self.app.poll()
  self.assertIn('2 words · 8 characters · 11 bytes',self.app.connection.get())
  self.app.events.put(('transfer',(object(),{'words':5,'characters':20,'bytes':20})));self.app.poll()
  self.app.update_transfer({'words':1,'characters':4,'bytes':4})
  self.assertEqual(self.app.transferred,current)
  self.app.update_transfer({'words':-1,'characters':'bad','bytes':0})
  self.assertEqual(self.app.transferred,current)
  self.app.disconnect()
  self.assertIn('2 words · 8 characters · 11 bytes',self.app.connection.get())
  self.assertNotIn('Disconnected',self.app.connection.get())
  self.assertEqual(self.app.receiver_badge.cget('style'),'Tag.Grey.TLabel')

 def test_live_counts_cover_edits_paste_undo_clear_and_unicode(self):
  from ui import clipboard
  self.assertEqual(self.app.text_count.get(),'Words: 0  ·  Characters: 0')
  text=' a🙂  b\n\nc '
  self.app.text.insert('1.0',text);self.root.update()
  self.assertEqual(self.app.text_count.get(),f'Words: 3  ·  Characters: {len(text)}')
  self.app.text.edit_separator();self.app.text.insert('end','tail');self.root.update()
  self.assertIn(f'Characters: {len(text)+4}',self.app.text_count.get())
  clipboard(self.app.text,'undo');self.root.update()
  self.assertEqual(self.app.text_count.get(),f'Words: 3  ·  Characters: {len(text)}')
  try:previous=self.root.clipboard_get()
  except tk.TclError:previous=None
  try:
   self.root.clipboard_clear();self.root.clipboard_append('one  two\nthree')
   clipboard(self.app.text,'select_all');clipboard(self.app.text,'paste');self.root.update()
   self.assertEqual(self.app.text_count.get(),'Words: 3  ·  Characters: 14')
   clipboard(self.app.text,'clear');self.root.update()
   self.assertEqual(self.app.text_count.get(),'Words: 0  ·  Characters: 0')
  finally:
   self.root.clipboard_clear()
   if previous is not None:self.root.clipboard_append(previous)

 def test_random_pause_and_mistake_controls_can_both_be_enabled(self):
  self.app.random_pauses.set(True);self.app.mistakes.set(True)
  self.app.values['frequency'].set('3');self.app.values['pause_min'].set('1000');self.app.values['pause_max'].set('2000')
  config=self.app.timing()
  self.assertTrue(config['random_pauses']);self.assertTrue(config['mistakes'])
  self.assertIn('1–3 characters',self.app.pause_summary.get())
  self.app.values['frequency'].set('0');self.assertIn('Pauses off',self.app.pause_summary.get())

if __name__=='__main__':unittest.main()
