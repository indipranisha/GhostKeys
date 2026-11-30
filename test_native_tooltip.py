import ctypes
import sys
import tkinter as tk
import unittest
from ui import theme,Button

class NativeTooltipTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  try:cls.root=tk.Tk()
  except tk.TclError as error:raise unittest.SkipTest(str(error))
  cls.root.title('GhostKeys native tooltip regression');theme(cls.root);cls.root.update()
 @classmethod
 def tearDownClass(cls):cls.root.update();cls.root.destroy()
 def tearDown(self):
  for child in self.root.winfo_children():child.destroy()
  self.root.update();__import__('gc').collect()
 def test_native_registration_updates_and_releases(self):
  if sys.platform not in ('darwin','win32'):self.skipTest('Native Mac/Windows controls')
  button=Button(self.root,text='About');button.pack(side='right',padx=10,pady=10);self.root.update()
  tip=button.tooltip.native;self.assertIsNotNone(tip);self.assertTrue(tip.ready)
  self.assertIsNone(button.tooltip.window)
  if sys.platform=='darwin':
   self.assertEqual(tip.kind,'AppKit');self.assertEqual(str(tip.owner),'About')
   old=tip.rect;self.root.geometry('900x500');self.root.update()
   self.assertNotEqual(tip.rect,old)
   x,y,w,h=tip.rect;self.assertGreaterEqual(x,0);self.assertGreaterEqual(y,0)
   self.assertLessEqual(x+w,tip.view.bounds().size.width)
   self.assertLessEqual(y+h,tip.view.bounds().size.height)
  else:
   self.assertEqual(tip.kind,'Windows')
   self.assertEqual(ctypes.sizeof(tip.info),72 if ctypes.sizeof(ctypes.c_void_p)==8 else 48)
   self.assertEqual(tip.user.SendMessageW(tip.hwnd,0x400+13,0,0),1)
  button.destroy();self.assertFalse(tip.ready);self.assertIsNone(tip.widget)
  self.assertIsNone(button.tooltip.native_after_id)

if __name__=='__main__':unittest.main()
