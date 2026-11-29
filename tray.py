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
            def disarm_(self,sender):self.owner.emit('disarm')
            def quit_(self,sender):self.owner.emit('quit')
        _MAC_TARGET_CLASS=GhostKeysMenuTarget
    return _MAC_TARGET_CLASS

def desktop_supports_tray(icon):
    if sys.platform!='linux':return True
    backend=type(icon).__module__
    if '_xorg' in backend:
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

class Tray:
    def __init__(self,commands,role='receiver'):
        self.commands,self.role=commands,role
        self.ready=threading.Event();self.available=False;self.error='';self.icon=None
        self.can_restore=False;self._status_item=self._target=self._menu=None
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
            if self.role=='receiver':items.append(pystray.MenuItem('Disarm receiver',action('disarm')))
            items.append(pystray.MenuItem('Quit '+self.role,action('quit')))
            self.icon=pystray.Icon('GhostKeys-'+self.role,image,'GhostKeys '+self.role.title(),pystray.Menu(*items))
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
        items=[('Show GhostKeys '+self.role.title(),'showWindow:')]
        if self.role=='receiver':items.append(('Disarm receiver','disarm:'))
        items.append(('Quit '+self.role,'quit:'))
        for title,action in items:
            item=AppKit.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title,action,'')
            item.setTarget_(self._target);item.setEnabled_(True);self._menu.addItem_(item)
        self._status_item.setMenu_(self._menu)
        self.available=True;self.can_restore=True;self.ready.set()
    def minimize(self,root):
        if self.available and self.can_restore and self.ready.is_set():root.withdraw()
        else:root.iconify()
    def close(self):
        if self._status_item:
            import AppKit
            AppKit.NSStatusBar.systemStatusBar().removeStatusItem_(self._status_item);self._status_item=None
        if self.icon:self.icon.stop()
        self._menu=None
        if self._target:self._target.owner=None;self._target=None
        self.available=False;self.can_restore=False
