"""Native Mac menu-bar integration; Windows/Linux use a verified pystray restore action."""
import sys
import threading
from pathlib import Path
from io import BytesIO
from brand import small_png

_MAC_TARGET_CLASS=None

def mac_target_class():
    global _MAC_TARGET_CLASS
    if _MAC_TARGET_CLASS is None:
        from Foundation import NSObject
        class GhostKeysMenuTarget(NSObject):
            def showWindow_(self,sender):self.owner.emit('show')
            def minimizeWindow_(self,sender):self.owner.emit('hide')
            def disarm_(self,sender):self.owner.emit('disarm')
            def quit_(self,sender):self.owner.emit('quit')
        _MAC_TARGET_CLASS=GhostKeysMenuTarget
    return _MAC_TARGET_CLASS

def desktop_supports_tray(icon):
    if sys.platform!='linux':return True
    backend=type(icon).__module__
    if '_xorg' in backend or '_gtk' in backend:
        try:
            from Xlib import display
            connection=display.Display()
            try:
                selection=connection.intern_atom('_NET_SYSTEM_TRAY_S'+str(connection.get_default_screen()))
                owner=connection.get_selection_owner(selection)
                return bool(owner and getattr(owner,'id',0))
            finally:connection.close()
        except Exception:return False
    if '_appindicator' in backend:
        try:
            from gi.repository import Gio,GLib
            bus=Gio.bus_get_sync(Gio.BusType.SESSION,None)
            reply=bus.call_sync('org.freedesktop.DBus','/org/freedesktop/DBus','org.freedesktop.DBus','NameHasOwner',GLib.Variant('(s)',('org.kde.StatusNotifierWatcher',)),GLib.VariantType.new('(b)'),Gio.DBusCallFlags.NONE,1000,None)
            return bool(reply.unpack()[0])
        except Exception:return False
    return True

def interactive_icon_class(base):
    """Xorg only supports a left default action; bridge right-click into Tk.

    This adapter is deliberately isolated and exercised against pystray 0.19.x.
    Both callbacks queue work; Tk menus must run on the main UI thread.
    """
    if sys.platform=='linux' and '_xorg' in base.__module__:
        class MenuIcon(base):
            __module__=base.__module__
            def _create_window(self):
                from Xlib import X
                window=super()._create_window()
                window.change_attributes(event_mask=X.ExposureMask|X.StructureNotifyMask|X.ButtonPressMask)
                return window
            def _on_button_press(self,event):
                if event.detail==3:self.ghostkeys_menu()
                elif event.detail==1:self()
            def _assert_icon_data(self,width,height):
                # pystray 0.19.x refers to Image.LANCZOS, removed in Pillow 10.
                from PIL import Image
                if self._icon_data and self._icon_data.size==(width,height):return
                self._icon_data=Image.new('RGB',(width,height))
                self._icon_data.paste(self._icon.resize((width,height),Image.Resampling.LANCZOS))
                self._icon_data.tostring=self._icon_data.tobytes
        return MenuIcon
    return base

class Tray:
    def __init__(self,commands,role='receiver'):
        self.commands,self.role=commands,role
        self.ready=threading.Event();self.available=False;self.error='';self.icon=None
        self.can_restore=False;self._status_item=self._target=self._menu=None
        self._popup=None;self._closed=False
    def emit(self,action):
        self.commands.put(('window',action) if self.role=='sender' else action)
    def start(self):
        try:
            if sys.platform=='darwin':self._start_mac();return
            import pystray
            from PIL import Image
            image=Image.open(BytesIO(small_png())).convert('RGBA').resize((64,64))
            def action(name):return lambda *args:self.emit(name)
            items=[pystray.MenuItem('Show GhostKeys '+self.role.title(),action('show'),default=True)]
            items.append(pystray.MenuItem('Minimize to tray',action('hide')))
            if self.role=='receiver':items.append(pystray.MenuItem('Disarm receiver',action('disarm')))
            items.append(pystray.MenuItem('Quit '+self.role,action('quit')))
            icon_class=interactive_icon_class(pystray.Icon)
            self.icon=icon_class('GhostKeys-'+self.role,image,'GhostKeys '+self.role.title(),pystray.Menu(*items))
            self.icon.ghostkeys_menu=action('menu')
            if not desktop_supports_tray(self.icon):
                self.error='This desktop has no tray host; minimize uses the taskbar. Reopen the shortcut to restore.'
                return
            def setup(icon):
                try:
                    icon.visible=True
                    self.can_restore=bool(icon.HAS_MENU or icon.HAS_DEFAULT_ACTION)
                    self.available=self.can_restore;self.ready.set()
                except Exception as error:self.error='Tray unavailable: '+str(error)
            def run():
                try:self.icon.run(setup=setup)
                except Exception as error:self.error='Tray unavailable: '+str(error);self.available=False;self.can_restore=False
                finally:
                    self.available=False;self.can_restore=False
                    if not self._closed:self.emit('show')
            threading.Thread(target=run,daemon=True).start()
        except Exception as error:self.error='Tray unavailable; minimize uses the taskbar/Dock. '+str(error)
    def _start_mac(self):
        import AppKit
        self._target=mac_target_class().alloc().init();self._target.owner=self
        self._status_item=AppKit.NSStatusBar.systemStatusBar().statusItemWithLength_(AppKit.NSVariableStatusItemLength)
        from Foundation import NSData
        png=small_png();image=AppKit.NSImage.alloc().initWithData_(NSData.dataWithBytes_length_(png,len(png)))
        if image is None:raise ValueError('GhostKeys logo is missing')
        image.setSize_(AppKit.NSMakeSize(20,20));image.setTemplate_(False)
        button=self._status_item.button();button.setImage_(image);button.setToolTip_('GhostKeys '+self.role.title())
        self._menu=AppKit.NSMenu.alloc().initWithTitle_('GhostKeys');self._menu.setAutoenablesItems_(False)
        items=[('Show Window — GhostKeys '+self.role.title(),'showWindow:'),('Minimize to tray','minimizeWindow:')]
        if self.role=='receiver':items.append(('Disarm receiver','disarm:'))
        items.append(('Quit '+self.role,'quit:'))
        for title,action in items:
            item=AppKit.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title,action,'')
            item.setTarget_(self._target);item.setEnabled_(True);self._menu.addItem_(item)
        self._status_item.setMenu_(self._menu)
        self._status_item.setVisible_(True)
        self.available=True;self.can_restore=True;self.ready.set()
    def usable(self):
        if sys.platform=='darwin' and self._status_item is not None:
            if not self._status_item.isVisible() or self._status_item.menu() is None:return False
        return self.available and self.can_restore and self.ready.is_set() and (self.icon is None or desktop_supports_tray(self.icon))
    def minimize(self,root):
        if self.usable():root.withdraw();return True
        self.error='Tray unavailable; minimized to taskbar/Dock. Reopen the GhostKeys shortcut to restore.'
        root.iconify();return False
    def check(self,root):
        # Never leave a withdrawn window stranded when a panel/tray host exits.
        if root.state()=='withdrawn' and not self.usable():
            root.deiconify();root.iconify()
    def popup(self,root):
        import tkinter as tk
        if self._popup:self._popup.destroy()
        menu=self._popup=tk.Menu(root,tearoff=False)
        menu.add_command(label='Show GhostKeys '+self.role.title(),command=lambda:self.emit('show'))
        menu.add_command(label='Minimize to tray',command=lambda:self.emit('hide'))
        menu.add_separator()
        if self.role=='receiver':menu.add_command(label='Disarm receiver',command=lambda:self.emit('disarm'))
        menu.add_command(label='Quit '+self.role,command=lambda:self.emit('quit'))
        try:menu.tk_popup(root.winfo_pointerx(),root.winfo_pointery())
        finally:menu.grab_release()
    def close(self):
        self._closed=True
        if self._popup:self._popup.destroy();self._popup=None
        if self._status_item:
            import AppKit
            AppKit.NSStatusBar.systemStatusBar().removeStatusItem_(self._status_item);self._status_item=None
        if self.icon:self.icon.stop()
        self._menu=None
        if self._target:self._target.owner=None;self._target=None
        self.available=False;self.can_restore=False
