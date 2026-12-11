import tempfile
import unittest
from unittest.mock import patch
from ghostkeys_cli_sender.cli import Editor, Session, execute, parser
from ghostkeys_cli_sender.support import Store

class EditorTests(unittest.TestCase):
    def test_selection_unicode_undo_redo_and_clear(self):
        editor=Editor();editor.put('A  café.\n✓');editor.selection=(3,7)
        self.assertEqual(editor.selected(),'café');editor.paste('text');self.assertEqual(editor.text,'A  text.\n✓')
        editor.undo();self.assertEqual(editor.text,'A  café.\n✓');editor.redo();self.assertEqual(editor.text,'A  text.\n✓')
        editor.put('');editor.undo();self.assertEqual(editor.text,'A  text.\n✓')
    def test_clipboard_commands_and_editor_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Session(Store('sender',tmp),quiet=True);s.editor.put('text\nTwo  spaces.')
            with patch('ghostkeys_cli_sender.cli.clipboard_set') as copied,patch('ghostkeys_cli_sender.cli.clipboard_get',return_value='new'):
                execute(s,parser().parse_args(['select-all']),True);execute(s,parser().parse_args(['copy']),True)
                copied.assert_called_with('text\nTwo  spaces.');execute(s,parser().parse_args(['cut']),True);self.assertEqual(s.editor.text,'')
                execute(s,parser().parse_args(['paste']),True);self.assertEqual(s.editor.text,'new')
            with patch.object(Session,'running',new_callable=lambda:property(lambda _:True)):
                with self.assertRaises(ValueError):execute(s,parser().parse_args(['clear']),True)
    def test_control_characters_rejected_and_newlines_normalized(self):
        e=Editor();e.put('a\r\nb\rc');self.assertEqual(e.text,'a\nb\nc')
        with self.assertRaises(ValueError):e.put('bad\ttext')

class SafetyTests(unittest.TestCase):
    def test_destination_draft_cannot_change_under_a_live_tunnel(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Session(Store('sender',tmp),quiet=True);s.client=object();old=s.config.copy()
            with self.assertRaises(ValueError):execute(s,parser().parse_args(['set','host=other.test']),True)
            self.assertEqual(s.config,old)
    def test_cancel_restores_metadata_and_discards_pairing_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Session(Store('sender',tmp),quiet=True);old=s.config.copy();s.config['wpm']=800;s.draft_token='t'*43
            execute(s,parser().parse_args(['cancel']),True)
            self.assertEqual(s.config,old);self.assertIsNone(s.draft_token)
    def test_stdin_is_utf8_even_with_a_different_text_stream_encoding(self):
        import io
        from ghostkeys_cli_sender.cli import stdin_text
        stream=io.TextIOWrapper(io.BytesIO('café\r\n✓  '.encode()),encoding='cp1252')
        with patch('sys.stdin',stream):self.assertEqual(stdin_text(),'café\n✓  ')

class InterruptedConnectTests(unittest.TestCase):
    def test_ctrl_c_during_connect_closes_partial_transport(self):
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as tmp:
            session=Session(Store('sender',tmp),quiet=True);session.config.update(host='receiver.test',username='test')
            tunnel=Mock();tunnel.connect.side_effect=KeyboardInterrupt
            with patch('ghostkeys_cli_sender.cli.Tunnel',return_value=tunnel),patch.object(session,'credentials',return_value=('', 't'*43)):
                with self.assertRaises(KeyboardInterrupt):session.connect()
            tunnel.close.assert_called_once();self.assertIsNone(session.client)

class AcknowledgedEditorTests(unittest.TestCase):
    def test_editing_never_marks_changed_editor_text_as_already_sent(self):
        with tempfile.TemporaryDirectory() as tmp:
            session=Session(Store('sender',tmp),quiet=True);session.editor.put('old');session.acknowledged=3
            execute(session,parser().parse_args(['clear']),True);self.assertEqual(session.acknowledged,0)
            session.acknowledged=3;execute(session,parser().parse_args(['undo']),True)
            self.assertEqual(session.editor.text,'old');self.assertEqual(session.acknowledged,0)
