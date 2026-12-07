import tkinter as tk
from tkinter import ttk
import unittest
from ui import bind_clipboard,clipboard,theme,header,about

class ClipboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:cls.root=tk.Tk();cls.root.withdraw()
        except tk.TclError as error:raise unittest.SkipTest('Desktop unavailable: '+str(error))
        try:cls.previous=cls.root.clipboard_get()
        except tk.TclError:cls.previous=None
    @classmethod
    def tearDownClass(cls):
        cls.root.clipboard_clear()
        if cls.previous is not None:cls.root.clipboard_append(cls.previous)
        cls.root.destroy()
    def test_text_copy_paste_and_undo(self):
        widget=tk.Text(self.root,undo=True);bind_clipboard(widget)
        widget.insert('1.0',' a  b\n\nc ');clipboard(widget,'select_all');clipboard(widget,'copy')
        self.assertEqual(self.root.clipboard_get(),' a  b\n\nc ')
        clipboard(widget,'clear');clipboard(widget,'paste')
        self.assertEqual(widget.get('1.0','end-1c'),' a  b\n\nc ')
        clipboard(widget,'undo');self.assertEqual(widget.get('1.0','end-1c'),'')
        self.assertTrue(widget.bind('<Control-v>'));self.assertTrue(widget.bind('<Button-3>'))
        widget.destroy()
    def test_redo_restores_an_undone_edit_and_disabled_editor_blocks_it(self):
        widget=tk.Text(self.root,undo=True);bind_clipboard(widget)
        widget.insert('1.0','first');widget.edit_separator();widget.insert('end',' second')
        clipboard(widget,'undo');self.assertEqual(widget.get('1.0','end-1c'),'first')
        widget.configure(state='disabled');clipboard(widget,'redo')
        self.assertEqual(widget.get('1.0','end-1c'),'first')
        widget.configure(state='normal');clipboard(widget,'redo')
        self.assertEqual(widget.get('1.0','end-1c'),'first second')
        self.assertTrue(widget.bind('<Control-y>'));widget.destroy()

    def test_entry_selected_text_and_readonly(self):
        widget=ttk.Entry(self.root);bind_clipboard(widget);widget.insert(0,'left-token-right')
        widget.selection_range(5,10);clipboard(widget,'copy');self.assertEqual(self.root.clipboard_get(),'token')
        widget.selection_range(0,'end');clipboard(widget,'paste');self.assertEqual(widget.get(),'token')
        widget.configure(state='readonly');self.root.clipboard_clear();self.root.clipboard_append('replace')
        clipboard(widget,'paste');self.assertEqual(widget.get(),'token')
        clipboard(widget,'select_all');clipboard(widget,'copy');self.assertEqual(self.root.clipboard_get(),'token')
        widget.destroy()
    def test_disabled_editor_allows_copy_not_edits(self):
        widget=tk.Text(self.root);bind_clipboard(widget);widget.insert('1.0','snapshot');widget.configure(state='disabled')
        clipboard(widget,'select_all');clipboard(widget,'cut');self.assertEqual(self.root.clipboard_get(),'snapshot')
        clipboard(widget,'paste');self.assertEqual(widget.get('1.0','end-1c'),'snapshot');widget.destroy()

    def test_about_brand_and_compact_actions(self):
        from unittest.mock import Mock,patch
        root=tk.Toplevel(self.root);theme(root)
        self.addCleanup(root.destroy)
        header(root,'Sender',[])
        self.assertEqual((root._brand_logo.width(),root._brand_logo.height()),(40,40))
        self.assertEqual(str(ttk.Style(root).lookup('Title.TLabel','font')), 'TkDefaultFont 13 bold')
        update=Mock()
        def descendants(widget):
            return [child for node in widget.winfo_children() for child in [node,*descendants(node)]]
        about(root,update);dialog=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel))
        labels=[w.cget('text') for w in descendants(dialog) if isinstance(w,ttk.Label)]
        self.assertFalse(any('Icons:' in text for text in labels))
        self.assertIn('GhostKeys - Sent text remotely. Effortlessly!',labels)
        self.assertEqual(dialog._about_logo.width(),64)
        buttons={w.cget('text'):w for w in descendants(dialog) if isinstance(w,ttk.Button)}
        for name in ('Open repository','Check for updates'):
            self.assertTrue(buttons[name].cget('style').endswith('Compact.TButton'))
            self.assertFalse(buttons[name].cget('image'))
        with patch('ui.webbrowser.open') as open_repo:
            buttons['Open repository'].invoke();open_repo.assert_called_once()
        logo=dialog._about_logo
        buttons['Check for updates'].invoke();update.assert_called_once()
        self.assertIsNone(logo.name)

    def test_about_reuses_window_and_reopens_after_close(self):
        root=tk.Toplevel(self.root);theme(root);self.addCleanup(root.destroy)
        # Windows maps transient dialogs only after their owner is mapped.
        root.deiconify();root.update();self.assertTrue(root.winfo_viewable())
        dialog=about(root)
        root.update();self.assertTrue(dialog.winfo_viewable())
        for _ in range(25):self.assertIs(about(root),dialog)
        self.assertEqual(len([w for w in root.winfo_children() if isinstance(w,tk.Toplevel)]),1)
        dialog.withdraw();self.assertIs(about(root),dialog)
        root.update()
        self.assertEqual(dialog.state(),'normal')
        self.assertTrue(dialog.winfo_viewable())
        dialog.destroy();self.assertIsNone(root._about_dialog)
        replacement=about(root)
        self.assertIsNot(replacement,dialog);self.assertTrue(replacement.winfo_exists())
if __name__=='__main__':unittest.main()
