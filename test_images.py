import base64
import unittest
from button_icons import ICONS
class IconTests(unittest.TestCase):
 def test_required_offline_png_images(self):
  for name in ('start','stop','pause','arm','disarm','quit','connect','disconnect','settings','about','update'):
   data=base64.b64decode(ICONS[name],validate=True);self.assertTrue(data.startswith(b'\x89PNG\r\n\x1a\n'),name)
 def test_images_are_disposed_on_window_destroy(self):
  import tkinter as tk
  from ui import theme,Button
  try:root=tk.Tk();root.withdraw()
  except tk.TclError as error:self.skipTest(str(error))
  theme(root);button=Button(root,text='About');button.pack()
  images=list(root._button_images.values())+[root._window_icon]
  images.extend(photo for _,photos in root._rounded_button_styles.values() for photo in photos)
  root.destroy()
  self.assertTrue(all(photo.name is None for photo in images))
 def test_receiver_qr_and_eye_icons_are_offline_images(self):
  import tkinter as tk
  from button_icons import image
  try:root=tk.Tk();root.withdraw()
  except tk.TclError as error:self.skipTest(str(error))
  try:
   for name in ('qr','eye','eye_off'):
    photo=image(root,name);self.assertEqual((photo.width(),photo.height()),(24,24))
  finally:root.destroy()

if __name__=='__main__':unittest.main()
