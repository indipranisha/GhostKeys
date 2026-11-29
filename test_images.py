import base64
import unittest
from button_icons import ICONS
class IconTests(unittest.TestCase):
 def test_required_offline_png_images(self):
  for name in ('start','stop','pause','arm','disarm','quit','connect','disconnect','settings','about','update'):
   data=base64.b64decode(ICONS[name],validate=True);self.assertTrue(data.startswith(b'\x89PNG\r\n\x1a\n'),name)
if __name__=='__main__':unittest.main()
