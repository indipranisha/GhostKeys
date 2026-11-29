"""Native receiver checks: isolated X11 input, Windows ABI, macOS tested locally."""
import ctypes
import os
import shutil
import sys
import tkinter as tk
import unittest

class NativeBackendTests(unittest.TestCase):
 def test_windows_input_structure(self):
  if sys.platform!='win32':self.skipTest('Windows-only ABI check')
  from backend import INPUT
  self.assertEqual(ctypes.sizeof(INPUT),40 if ctypes.sizeof(ctypes.c_void_p)==8 else 28)
 def test_windows_isolated_keyboard_and_backspace(self):
  if sys.platform!='win32':self.skipTest('Windows-only native input check')
  from ctypes import wintypes
  from backend import Backend
  root=tk.Tk();root.title('Isolated native input test');self.addCleanup(root.destroy)
  text=tk.Text(root);text.pack();root.update();text.focus_force();root.update()
  backend=Backend();pid=wintypes.DWORD()
  backend.user32.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
  backend.user32.GetWindowThreadProcessId(backend.focus(),ctypes.byref(pid))
  if pid.value!=os.getpid():self.skipTest('Runner cannot foreground the isolated input window')
  expected='a  b\n\nc '
  for char in expected+'x\bz':
   backend.user32.GetWindowThreadProcessId(backend.focus(),ctypes.byref(pid))
   self.assertEqual(pid.value,os.getpid(),'Isolated test lost focus; refusing input')
   backend.emit(char);root.update()
  import time
  deadline=time.monotonic()+2
  while text.get('1.0','end-1c')!=expected+'z' and time.monotonic()<deadline:root.update();time.sleep(.02)
  self.assertEqual(text.get('1.0','end-1c'),expected+'z')
 def test_x11_keyboard_and_backspace(self):
  if sys.platform!='linux' or not os.environ.get('DISPLAY') or not shutil.which('xdotool'):self.skipTest('Requires X11 and xdotool')
  try:from backend import Backend
  except ImportError as error:self.skipTest(str(error))
  root=tk.Tk();root.title('Isolated keyboard test');self.addCleanup(root.destroy)
  text=tk.Text(root);text.pack();root.update();text.focus_force();root.update()
  backend=Backend();self.addCleanup(backend.display.close)
  backend.check()
  expected='a  b\n\nc '
  for char in expected:backend.emit(char);root.update()
  for char in ('x','\b','z'):backend.emit(char);root.update()
  self.assertEqual(text.get('1.0','end-1c'),expected+'z')
if __name__=='__main__':unittest.main()
