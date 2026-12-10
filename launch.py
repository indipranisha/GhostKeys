"""Two-second, logo-only desktop splash; unsupported transparency skips the splash."""
import sys
import time
import tkinter as tk
from pathlib import Path

DURATION=2.0
LOGO_HEIGHT=300

class XShape:
    """X11 shaped window + compositor alpha; the desktop outside the logo stays visible."""
    def __init__(self):
        import ctypes as c
        from ctypes.util import find_library
        self.c=c;self.x=c.CDLL(find_library('X11'));self.ext=c.CDLL(find_library('Xext'))
        self.x.XOpenDisplay.argtypes=[c.c_char_p];self.x.XOpenDisplay.restype=c.c_void_p
        self.x.XDefaultScreen.argtypes=[c.c_void_p];self.x.XDefaultScreen.restype=c.c_int
        self.x.XInternAtom.argtypes=[c.c_void_p,c.c_char_p,c.c_int];self.x.XInternAtom.restype=c.c_ulong
        self.x.XGetSelectionOwner.argtypes=[c.c_void_p,c.c_ulong];self.x.XGetSelectionOwner.restype=c.c_ulong
        self.x.XCreateBitmapFromData.argtypes=[c.c_void_p,c.c_ulong,c.c_char_p,c.c_uint,c.c_uint];self.x.XCreateBitmapFromData.restype=c.c_ulong
        self.ext.XShapeCombineMask.argtypes=[c.c_void_p,c.c_ulong,c.c_int,c.c_int,c.c_int,c.c_ulong,c.c_int]
        self.ext.XShapeQueryExtension.argtypes=[c.c_void_p,c.POINTER(c.c_int),c.POINTER(c.c_int)];self.ext.XShapeQueryExtension.restype=c.c_int
        self.x.XFreePixmap.argtypes=[c.c_void_p,c.c_ulong];self.x.XFlush.argtypes=[c.c_void_p];self.x.XCloseDisplay.argtypes=[c.c_void_p]
        self.x.XQueryTree.argtypes=[c.c_void_p,c.c_ulong,c.POINTER(c.c_ulong),c.POINTER(c.c_ulong),c.POINTER(c.POINTER(c.c_ulong)),c.POINTER(c.c_uint)]
        self.x.XFree.argtypes=[c.c_void_p]
        self.x.XDefaultRootWindow.argtypes=[c.c_void_p];self.x.XDefaultRootWindow.restype=c.c_ulong
        self.x.XSetErrorHandler.argtypes=[c.c_void_p];self.x.XSetErrorHandler.restype=c.c_void_p
        self.x.XSync.argtypes=[c.c_void_p,c.c_int]
        self.display=self.x.XOpenDisplay(None)
        if not self.display:raise OSError('X11 display unavailable')
        screen=self.x.XDefaultScreen(self.display)
        atom=self.x.XInternAtom(self.display,('_NET_WM_CM_S'+str(screen)).encode(),False)
        event,error=c.c_int(),c.c_int()
        if not self.x.XGetSelectionOwner(self.display,atom) or not self.ext.XShapeQueryExtension(self.display,c.byref(event),c.byref(error)):
            self.close();raise OSError('Desktop transparency unavailable')
    def apply(self,window,image,size):
        from PIL import Image
        c=self.c;mask=Image.new('L',size)
        mask.paste(image.getchannel('A'),((size[0]-image.width)//2,(size[1]-image.height)//2))
        # X bitmap rows are byte-padded and least-significant bit first.
        alpha=mask.tobytes();stride=(size[0]+7)//8;bits=bytearray(stride*size[1])
        for y in range(size[1]):
            for x in range(size[0]):
                if alpha[y*size[0]+x]>=128:bits[y*stride+x//8]|=1<<(x%8)
        pixmap=self.x.XCreateBitmapFromData(self.display,self.x.XDefaultRootWindow(self.display),bytes(bits),*size)
        if not pixmap:raise OSError('Could not create transparent logo mask')
        root,parent=c.c_ulong(),c.c_ulong();children=c.POINTER(c.c_ulong)();count=c.c_uint()
        errors=[];callback_type=c.CFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)
        previous=None
        def handle(display,event):
            if display==self.display:errors.append(True);return 0
            return callback_type(previous)(display,event) if previous else 0
        callback=callback_type(handle)
        previous=self.x.XSetErrorHandler(c.cast(callback,c.c_void_p))
        try:
            self.ext.XShapeCombineMask(self.display,window,0,0,0,pixmap,0)
            if self.x.XQueryTree(self.display,window,c.byref(root),c.byref(parent),c.byref(children),c.byref(count)) and parent.value!=root.value:
                self.ext.XShapeCombineMask(self.display,parent.value,0,0,0,pixmap,0)
            if children:self.x.XFree(children)
            self.x.XSync(self.display,False)
            if errors:raise OSError('Native transparency window is unavailable')
        finally:
            self.x.XSetErrorHandler(previous)
            self.x.XFreePixmap(self.display,pixmap)
    def close(self):
        if getattr(self,'display',None):self.x.XCloseDisplay(self.display);self.display=None

def supported(root):
    if sys.platform in ('darwin','win32'):return True
    try:
        shape=XShape();shape.close();return True
    except (OSError,AttributeError,TypeError):return False

class MacSplash:
    """A native clear, borderless panel avoids Tk/Aqua's opaque image backing."""
    def __init__(self,root):
        import AppKit
        from Foundation import NSData
        import base64
        from io import BytesIO
        from PIL import Image
        from brand import LOGO_LARGE
        self.root=root;self.closed=False;self.callback=None
        image=Image.open(BytesIO(base64.b64decode(LOGO_LARGE))).convert('RGBA')
        image=image.crop(image.getchannel('A').getbbox())
        png=BytesIO();image.save(png,format='PNG');data=png.getvalue()
        self.logo=AppKit.NSImage.alloc().initWithData_(NSData.dataWithBytes_length_(data,len(data)))
        if self.logo is None:raise ValueError('Splash logo could not be loaded')
        width=LOGO_HEIGHT*image.width/image.height
        self.size=(round(width*1.3),round(LOGO_HEIGHT*1.3));self.logo_size=(width,LOGO_HEIGHT)
        frame=AppKit.NSScreen.mainScreen().visibleFrame()
        x=frame.origin.x+(frame.size.width-self.size[0])/2
        y=frame.origin.y+(frame.size.height-self.size[1])/2
        self.window=AppKit.NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(AppKit.NSMakeRect(x,y,*self.size),AppKit.NSWindowStyleMaskBorderless,AppKit.NSBackingStoreBuffered,False)
        self.window.setReleasedWhenClosed_(False);self.window.setTitle_('GhostKeys launch')
        self.window.setOpaque_(False);self.window.setBackgroundColor_(AppKit.NSColor.clearColor());self.window.setHasShadow_(False)
        self.window.setLevel_(AppKit.NSFloatingWindowLevel);self.window.setIgnoresMouseEvents_(True)
        self.view=AppKit.NSImageView.alloc().initWithFrame_(AppKit.NSMakeRect(0,0,*self.size))
        self.view.setImage_(self.logo);self.view.setImageScaling_(AppKit.NSImageScaleProportionallyUpOrDown)
        self.window.setContentView_(self.view)
        self.started=time.monotonic();root.withdraw();self.window.orderFrontRegardless()
        root.bind('<Destroy>',lambda event:self.finish(False) if event.widget is root else None,add='+')
        self.frame()
    def frame(self):
        if self.closed:return
        from AppKit import NSMakeRect
        elapsed=time.monotonic()-self.started
        if elapsed>=DURATION:self.finish();return
        progress=max(0,min(1,(elapsed-(DURATION-.5))/.5));ease=progress*progress*(3-2*progress)
        width,height=(self.logo_size[0]*(1+.25*ease),self.logo_size[1]*(1+.25*ease))
        self.view.setFrame_(NSMakeRect((self.size[0]-width)/2,(self.size[1]-height)/2,width,height))
        self.window.setAlphaValue_(1-ease)
        self.callback=self.root.after(16,self.frame)
    def finish(self,reveal=True):
        if self.closed:return
        self.closed=True
        if self.callback:
            try:self.root.after_cancel(self.callback)
            except tk.TclError:pass
            self.callback=None
        self.window.orderOut_(None);self.window.close()
        if reveal:
            try:self.root.deiconify()
            except tk.TclError:pass


def show(root):
    if sys.platform=='darwin':
        try:return MacSplash(root)
        except (ImportError,OSError,ValueError,AttributeError,TypeError):
            root.deiconify();return None
    if not supported(root):
        root.deiconify();return None
    from PIL import Image,ImageTk
    splash=None;shape=None
    try:
        root.withdraw()
        splash=tk.Toplevel(root);splash.withdraw();splash.overrideredirect(True)
        splash.attributes('-topmost',True)
        transparent='#ff00ff'
        if sys.platform=='darwin':
            splash.configure(background='systemTransparent');splash.attributes('-transparent',True)
            background='systemTransparent'
        elif sys.platform=='win32':
            background=transparent;splash.configure(background=background);splash.attributes('-transparentcolor',background)
        else:
            shape=XShape();background='#f0f5f5';splash.configure(background=background)
        import base64
        from io import BytesIO
        from brand import LOGO_LARGE
        original=Image.open(BytesIO(base64.b64decode(LOGO_LARGE))).convert('RGBA')
        original=original.crop(original.getchannel('A').getbbox())
        width=round(LOGO_HEIGHT*original.width/original.height)
        size=(round(width*1.3),round(LOGO_HEIGHT*1.3))
        x=(root.winfo_screenwidth()-size[0])//2;y=(root.winfo_screenheight()-size[1])//2
        splash.geometry(f'{size[0]}x{size[1]}+{x}+{y}')
        canvas=tk.Label(splash,highlightthickness=0,borderwidth=0,background=background,padx=0,pady=0)
        canvas.place(x=0,y=0,relwidth=1,relheight=1)
        start=time.monotonic();callback=None;ended=False
        def finish():
            nonlocal ended
            if ended:return
            ended=True
            if callback:
                try:root.after_cancel(callback)
                except tk.TclError:pass
            if shape:shape.close()
            try:splash.destroy()
            except tk.TclError:pass
            try:root.deiconify()
            except tk.TclError:pass
        def frame():
            nonlocal callback
            try:
                elapsed=time.monotonic()-start
                if elapsed>=DURATION:finish();return
                progress=max(0,min(1,(elapsed-1.5)/.5));ease=progress*progress*(3-2*progress)
                scale=1+.25*ease
                image=original.resize((round(width*scale),round(LOGO_HEIGHT*scale)),Image.Resampling.LANCZOS)
                if shape:shape.apply(splash.winfo_id(),image,size)
                if sys.platform=='win32':
                    # Colorkey corners must be opaque before Windows applies window transparency.
                    base=Image.new('RGBA',image.size,(255,0,255,255));base.alpha_composite(image);image=base.convert('RGB')
                splash._logo=ImageTk.PhotoImage(image,master=splash);canvas.configure(image=splash._logo)
                splash.attributes('-alpha',1-ease)
                callback=root.after(16,frame)
            except (tk.TclError,OSError):finish()
        root.bind('<Destroy>',lambda event:finish() if event.widget is root else None,add='+')
        # Realize/flush the Tk native window before the separate XShape connection uses its XID.
        splash.winfo_id();splash.update_idletasks();splash.update()
        if sys.platform=='darwin':
            # Explicitly clear the native window's rectangular backing and shadow.
            from AppKit import NSApplication,NSColor
            splash.title('GhostKeys launch')
            splash.update_idletasks()
            for window in NSApplication.sharedApplication().windows():
                if str(window.title())=='GhostKeys launch':
                    window.setOpaque_(False);window.setBackgroundColor_(NSColor.clearColor());window.setHasShadow_(False)
                    break
        if shape:splash.winfo_pointerxy()
        splash.deiconify();frame()
        return splash
    except (tk.TclError,OSError,AttributeError,TypeError,ImportError):
        if shape:shape.close()
        if splash:
            try:splash.destroy()
            except tk.TclError:pass
        root.deiconify();return None
