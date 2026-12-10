import pathlib,unittest
from types import SimpleNamespace
from app_support import available_shortcuts
class ParityContractTests(unittest.TestCase):
 def test_shortcuts_match_registered_actions(self):
  root=SimpleNamespace(_ghostkeys_shortcut_actions={'Settings','Disconnect','Arm','Disarm'})
  self.assertEqual({label for label,key in available_shortcuts(root)},root._ghostkeys_shortcut_actions)
 def test_about_has_escape_and_native_control_handling(self):
  import inspect,ui
  source=inspect.getsource(ui.about)
  self.assertIn("<Escape>",source);self.assertIn('hide_native_dialog_controls(dialog)',source)
 def test_receiver_has_disconnect_and_single_settings_window(self):
  path=pathlib.Path(__file__).with_name('receiver.py')
  if not path.exists():self.skipTest('Receiver-only contract')
  source=path.read_text();self.assertIn("'Disconnect':gate.disconnect",source);self.assertIn('_receiver_settings_dialog',source)
