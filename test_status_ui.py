import time
import tkinter as tk
from tkinter import ttk
import unittest
from ui import theme,Button,ConnectionLight,StatusTag,StatusToggle

class StatusUITests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  try:cls.root=tk.Tk()
  except tk.TclError as error:raise unittest.SkipTest(str(error))
  theme(cls.root);cls.root.update()
 @classmethod
 def tearDownClass(cls):cls.root.update();cls.root.destroy()
 def tearDown(self):
  for widget in self.root.winfo_children():widget.destroy()
  self.root.update();__import__('gc').collect()
 def test_exact_status_labels_and_semantic_colors(self):
  ssh=ConnectionLight(self.root);ssh.pack();tag=StatusTag(self.root);tag.pack()
  for connected,label,color in [(True,'SSH: Connected','Green'),(False,'SSH: Disconnected','Red')]:
   ssh.set(connected);self.assertEqual(ssh.label.cget('text'),label);self.assertEqual(ssh.label.cget('style'),f'Tag.{color}.TLabel')
  for armed,label,color in [(True,'Receiver: Armed','Green'),(False,'Receiver: Disarmed','Red'),(None,'Receiver: Unavailable','Grey')]:
   tag.receiver(armed);self.assertEqual(tag.cget('text'),label);self.assertEqual(tag.cget('style'),f'Tag.{color}.TLabel')
 def test_button_text_contrast_in_normal_pressed_and_disabled_states(self):
  style=ttk.Style(self.root)
  def luminance(value):
   parts=[v/65535 for v in self.root.winfo_rgb(value)]
   parts=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in parts]
   return sum(v*w for v,w in zip(parts,(.2126,.7152,.0722)))
  for name in ['TButton','Primary.TButton','Danger.TButton','Compact.TButton','Icon.TButton','Status.Green.TButton','Status.Red.TButton']:
   for states in [(),('active',),('pressed',),('disabled',)]:
    fg=luminance(style.lookup(name,'foreground',states));bg=luminance(style.lookup(name,'background',states))
    self.assertGreaterEqual((max(fg,bg)+.05)/(min(fg,bg)+.05),4.5,(name,states))
 def test_icon_button_tooltip_shows_and_disposes_on_destroy(self):
  from unittest.mock import patch
  button=Button(self.root,text='',icon='copy',tooltip='Copy token',style='Icon.TButton');button.pack();self.root.update()
  self.assertEqual(button.cget('text'),'');self.assertTrue(button.cget('image'))
  if button.tooltip.native:
   native=button.tooltip.native;self.assertTrue(native.ready)
   button.event_generate('<Enter>');self.root.update();self.assertIsNone(button.tooltip.window)
   button.destroy();self.assertFalse(native.ready);self.assertIsNone(button.tooltip.native)
   self.assertIsNone(button.tooltip.widget);return
  button.event_generate('<Enter>');deadline=time.monotonic()+2
  while button.tooltip.window is None and time.monotonic()<deadline:self.root.update();time.sleep(.01)
  self.assertIsNotNone(button.tooltip.window)
  self.assertEqual(button.tooltip.window.winfo_children()[0].cget('text'),'Copy token')
  button.destroy();self.assertIsNone(button.tooltip.window);self.assertIsNone(button.tooltip.after_id)
  self.assertIsNone(button.tooltip.widget)
 def test_plain_fallback_uses_system_font_without_focus_popup(self):
  from unittest.mock import patch
  with patch('native_tooltip.create_tooltip',return_value=None):
   button=Button(self.root,text='About');button.pack();self.root.update()
   self.assertEqual(button.bind('<FocusIn>'),'')
   button.event_generate('<Enter>');deadline=time.monotonic()+2
   while button.tooltip.window is None and time.monotonic()<deadline:self.root.update();time.sleep(.01)
   label=button.tooltip.window.winfo_children()[0]
   self.assertEqual(label.cget('font'),'TkTooltipFont');self.assertEqual(label.cget('text'),'About')
   self.assertEqual(label.cget('relief'),'solid');self.assertEqual(int(label.cget('borderwidth')),1)
   self.assertNotEqual(label.cget('background'),'#18283f')
   button.event_generate('<Leave>');self.root.update();self.assertIsNone(button.tooltip.window)
 def test_all_button_classes_have_tooltips(self):
  button=Button(self.root,text='Connect');self.assertEqual(button.tooltip.text,'Connect')
 def test_status_ovals_show_confirmed_state_and_control_availability(self):
  clicked=[]
  network=StatusToggle(self.root,'Network',lambda:clicked.append('disconnect'))
  receiver=StatusToggle(self.root,'Receiver',lambda:clicked.append('arm'))
  network.pack();receiver.pack()
  self.root.update()
  network.set(False,enabled=False);self.assertIn('disabled',network.state())
  network.invoke();self.assertEqual(clicked,[])
  network.set(True,enabled=True);self.assertEqual(network.cget('text'),'Network: Connected')
  network.invoke();self.assertEqual(clicked,['disconnect'])
  receiver.set(True);self.assertEqual(receiver.cget('text'),'Receiver: Armed')
  self.assertTrue(network.cget('style').endswith('Status.Green.TButton'))
  oval_images=[photos for (base,_,radius),(_,photos) in self.root._rounded_button_styles.items() if base.startswith('Status.') and radius==20]
  self.assertTrue(oval_images)
  self.assertTrue(all((photo.width(),photo.height())==(64,44) for photos in oval_images for photo in photos))

if __name__=='__main__':unittest.main()
