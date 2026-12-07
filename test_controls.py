"""Sender UI behavior with real Tk and a fake authenticated receiver."""
import queue
import threading
import time
import tkinter as tk
import unittest
from unittest.mock import patch
from connection import DEFAULTS
from mac_sender import Sender
from common import STATUS_TIMEOUT_SECONDS

class SenderControlTests(unittest.TestCase):
 def setUp(self):
  try:self.root=tk.Tk();self.root.withdraw()
  except tk.TclError as error:raise unittest.SkipTest(str(error))
  with patch('mac_sender.secrets_for',return_value=('','')),patch('mac_sender.load_config',return_value=DEFAULTS.copy()):self.app=Sender(self.root)
  class Client:
   def __init__(self):self.calls=[];self.armed=False;self.revision=0
   def request(self,path,data=None):
    self.calls.append(path)
    if path=='arm':self.armed=True;self.revision+=1
    elif path=='disarm':self.armed=False;self.revision+=1
    return {'armed':self.armed,'state_revision':self.revision,'bytes':0,'port':8765,'ip':'127.0.0.1','version':'fixture'}
  self.client=Client();self.app.client=self.client
  # CI owns a disposable pasteboard. Never ask macOS to reveal clipboard data
  # belonging to another application, which can open a headless privacy prompt.
  if __import__('os').environ.get('GITHUB_ACTIONS')=='true':
   self.root.clipboard_clear();self.root.clipboard_append('GhostKeys CI clipboard fixture')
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
  self.app.receiver_armed=True;self.app.receiver_toggle.set(True)
  self.app.health.seen(time.monotonic()-STATUS_TIMEOUT_SECONDS)
  self.app.poll()
  self.assertIsNone(self.app.client);self.assertIsNone(self.app.receiver_armed)
  self.assertEqual(self.app.receiver_toggle.cget('text'),'Receiver: Unavailable')
  self.assertEqual(self.app.network_toggle.cget('text'),'Network: Disconnected')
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
  self.assertEqual(self.app.network_toggle.cget('text'),'Network: Connected')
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
  self.assertEqual(self.app.network_toggle.cget('text'),'Network: Disconnected')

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
  self.assertEqual(self.app.receiver_toggle.cget('style').endswith('Status.Grey.TButton'),True)

 def test_live_counts_cover_edits_paste_undo_clear_and_unicode(self):
  from ui import clipboard
  def editor_events():
   # Modified virtual events are window events. Do not drain unrelated native
   # idle/redraw work with unbounded update() on a withdrawn macOS window.
   import _tkinter
   for _ in range(100):
    if not self.root.tk.dooneevent(_tkinter.WINDOW_EVENTS | _tkinter.DONT_WAIT):return
   self.fail('Editor event queue did not settle')
  self.assertEqual(self.app.text_count.get(),'Words: 0  ·  Characters: 0  ·  Spaces: 0  ·  Sentences: 0')
  text=' a🙂  b\n\nc '
  self.app.text.insert('1.0',text);editor_events()
  self.assertEqual(self.app.text_count.get(),f'Words: 3  ·  Characters: {len(text)}  ·  Spaces: 4  ·  Sentences: 0')
  self.app.text.edit_separator();self.app.text.insert('end','tail');editor_events()
  self.assertIn(f'Characters: {len(text)+4}',self.app.text_count.get())
  clipboard(self.app.text,'undo');editor_events()
  self.assertEqual(self.app.text_count.get(),f'Words: 3  ·  Characters: {len(text)}  ·  Spaces: 4  ·  Sentences: 0')
  try:previous=self.root.clipboard_get()
  except tk.TclError:previous=None
  try:
   self.root.clipboard_clear();self.root.clipboard_append('one  two\nthree')
   clipboard(self.app.text,'select_all');clipboard(self.app.text,'paste');editor_events()
   self.assertEqual(self.app.text_count.get(),'Words: 3  ·  Characters: 14  ·  Spaces: 2  ·  Sentences: 0')
   clipboard(self.app.text,'clear');editor_events()
   self.assertEqual(self.app.text_count.get(),'Words: 0  ·  Characters: 0  ·  Spaces: 0  ·  Sentences: 0')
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

 def test_humanise_tab_groups_random_pauses_and_mistakes(self):
  from tkinter import ttk
  tabs=self.app.preference_tabs
  self.assertEqual([tabs.tab(tab,'text') for tab in tabs.tabs()],['Timing','Humanise','Batch'])
  page=tabs.nametowidget(tabs.tabs()[1])
  def descendants(widget):
   return [child for node in widget.winfo_children() for child in [node,*descendants(node)]]
  text=[widget.cget('text') for widget in descendants(page) if isinstance(widget,(ttk.Label,ttk.Checkbutton))]
  self.assertIn('Introduce typing mistakes',text)
  self.assertIn('Random pause interval (1–N chars)',text)
  self.assertIn('Pause interval · N chars (0 = off)',text)
  self.assertNotIn('Correct typing mistakes',text)
  self.assertFalse(any('A wrong letter is corrected' in label for label in text))

 def test_settings_compact_rows_and_cancel_preserve_credentials(self):
  from tkinter import ttk
  self.app.client=None
  before=self.app.config.copy();password=self.app.password;token=self.app.token
  with patch('mac_sender.save_config') as save:
   dialog=self.app.settings_dialog();self.root.update()
   self.assertIs(self.app.settings_dialog(),dialog)
   widgets=dialog.field_widgets
   self.assertEqual(widgets['host'].grid_info()['row'],widgets['ssh_port'].grid_info()['row'])
   self.assertEqual(widgets['local_port'].grid_info()['row'],widgets['receiver_port'].grid_info()['row'])
   self.assertLess(widgets['token'].grid_info()['row'],widgets['local_port'].grid_info()['row'])
   def descendants(widget):
    return [child for node in widget.winfo_children() for child in [node,*descendants(node)]]
   labels=[widget.cget('text') for widget in descendants(dialog) if isinstance(widget,ttk.Label)]
   self.assertNotIn('IP version',labels);self.assertNotIn('Sender IP',labels)
   self.assertFalse(hasattr(dialog,'ip_switch'))
   self.assertEqual(set(widgets),{'host','ssh_port','username','password','key_file','token','local_port','receiver_port'})
   dialog.fields['host'].set('192.0.2.5');dialog.fields['password'].set('unsaved')
   def buttons(widget):
    return [child for node in widget.winfo_children() for child in ([node] if isinstance(node,ttk.Button) else buttons(node))]
   next(w for w in buttons(dialog) if w.cget('text')=='Cancel').invoke()
   save.assert_not_called()
  self.assertEqual(self.app.config,before);self.assertEqual(self.app.password,password);self.assertEqual(self.app.token,token)

 def test_humanise_controls_fit_at_minimum_window_size(self):
  from tkinter import ttk
  self.root.deiconify();self.root.geometry('900x640')
  self.app.preference_tabs.select(1);self.root.update()
  page=self.app.preference_tabs.nametowidget(self.app.preference_tabs.tabs()[1])
  def descendants(widget):
   return [child for node in widget.winfo_children() for child in [node,*descendants(node)]]
  bottom=self.root.winfo_rooty()+self.root.winfo_height()
  for widget in descendants(page):
   if isinstance(widget,(ttk.Entry,ttk.Spinbox,ttk.Checkbutton)):
    self.assertLessEqual(widget.winfo_rooty()+widget.winfo_height(),bottom,str(widget))
    self.assertGreater(widget.winfo_width(),20)

 def test_repeated_settings_open_close_releases_dialog_resources(self):
  self.app.client=None
  for _ in range(20):
   dialog=self.app.settings_dialog()
   dialog.destroy()
   self.assertIsNone(self.app._settings_dialog)
   self.assertEqual(dialog.fields['host'].trace_info(),[])

 def test_settings_save_validates_ports_and_uses_ipv4_only(self):
  from tkinter import ttk
  self.app.client=None
  def buttons(widget):
   return [child for node in widget.winfo_children() for child in ([node] if isinstance(node,ttk.Button) else buttons(node))]
  with patch('mac_sender.save_config') as save,patch('mac_sender.messagebox.showerror') as error:
   dialog=self.app.settings_dialog()
   dialog.fields['host'].set('192.0.2.10')
   dialog.fields['username'].set('fixture');dialog.fields['token'].set('fixture-token')
   dialog.fields['ssh_port'].set('0')
   button=next(w for w in buttons(dialog) if w.cget('text')=='Save')
   button.invoke();error.assert_called_once();save.assert_not_called();self.assertTrue(dialog.winfo_exists())
   dialog.fields['ssh_port'].set('2222');dialog.fields['local_port'].set('8877');dialog.fields['receiver_port'].set('9988')
   button.invoke();save.assert_called_once()
   config=save.call_args.args[0]
   self.assertEqual((config['host'],config['ssh_port'],config['local_port'],config['receiver_port']),('192.0.2.10',2222,8877,9988))
   self.assertNotIn('ip_family',config);self.assertNotIn('sender_ip',config)
   self.assertFalse(dialog.winfo_exists())

 def test_settings_rejects_ipv6_without_saving(self):
  from tkinter import ttk
  self.app.client=None
  def buttons(widget):
   return [child for node in widget.winfo_children() for child in ([node] if isinstance(node,ttk.Button) else buttons(node))]
  with patch('mac_sender.save_config') as save,patch('mac_sender.messagebox.showerror') as error:
   dialog=self.app.settings_dialog()
   dialog.fields['host'].set('::1');dialog.fields['username'].set('fixture');dialog.fields['token'].set('fixture-token')
   next(w for w in buttons(dialog) if w.cget('text')=='Save').invoke()
   save.assert_not_called();error.assert_called_once()
   self.assertIn('IPv4',error.call_args.args[1]);self.assertTrue(dialog.winfo_exists())

 def test_connect_ignores_any_legacy_ip_family_setting(self):
  self.app.client=None;self.app.config.update(host='192.0.2.10',username='fixture',ip_family='IPv6');self.app.token='fixture-token'
  with patch('mac_sender.resolve_address',return_value='192.0.2.10') as resolve,patch('mac_sender.Tunnel') as tunnel:
   tunnel.return_value.connect.side_effect=OSError('fixture connection stopped')
   self.app.connect();self.pump(lambda:not self.app.connecting)
   resolve.assert_called_once_with('192.0.2.10','IPv4')

 def test_rounded_tabs_keyboard_navigation_retains_preferences(self):
  from tkinter import ttk
  self.root.deiconify();self.root.update()
  tabs=self.app.preference_tabs;tabs.select(0);tabs.focus_force();self.root.update()
  self.app.values['wpm'].set('123');self.app.values['frequency'].set('17')
  tabs.event_generate('<Right>');self.root.update()
  self.assertEqual(tabs.index(tabs.select()),1)
  tabs.event_generate('<Left>');self.root.update()
  self.assertEqual(tabs.index(tabs.select()),0)
  self.assertEqual(self.app.values['wpm'].get(),'123');self.assertEqual(self.app.values['frequency'].get(),'17')
  style=ttk.Style(self.root)
  tabstyle=tabs.cget('style')+'.Tab'
  self.assertEqual(str(style.lookup(tabstyle,'padding',('selected',))),str(style.lookup(tabstyle,'padding',('!selected',))))
  photos=list(tabs.photos);tabs.destroy()
  self.assertTrue(all(photo.name is None for photo in photos))

 def test_batch_toggle_locks_humanise_without_erasing_preferences(self):
  self.app.values['frequency'].set('7');self.app.values['pause_min'].set('100')
  self.app.values['pause_max'].set('250');self.app.mistakes.set(True)
  self.app.typing_mode.set('batch');self.app.batch_size.set('64');self.root.update()
  controls=[]
  def visit(widget):
   from tkinter import ttk
   for child in widget.winfo_children():
    if isinstance(child,(ttk.Entry,ttk.Spinbox,ttk.Checkbutton)):controls.append(child)
    visit(child)
  visit(self.app.humanise_page)
  self.assertTrue(controls);self.assertTrue(all(c.instate(['disabled']) for c in controls))
  config=self.app.timing();self.assertEqual(config['batch_size'],64)
  self.assertEqual(config['frequency'],7);self.assertTrue(config['mistakes'])
  self.app.typing_mode.set('char');self.root.update()
  self.assertTrue(all(not c.instate(['disabled']) for c in controls))
  self.assertEqual(self.app.values['frequency'].get(),'7')
  self.assertTrue(self.app.batch_size_entry.instate(['disabled']))

if __name__=='__main__':unittest.main()
