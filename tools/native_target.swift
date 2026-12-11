import AppKit
let root = URL(fileURLWithPath: CommandLine.arguments[1])
final class Delegate: NSObject, NSApplicationDelegate, NSTextViewDelegate {
 var window: NSWindow!; var text: NSTextView!
 func applicationDidFinishLaunching(_ notification: Notification) {
  window = NSWindow(contentRect:NSRect(x:200,y:200,width:700,height:400),styleMask:[.titled,.closable],backing:.buffered,defer:false)
  window.title = "GhostKeys CLI — Disposable Validation Target"
  let scroll=NSScrollView(frame:window.contentView!.bounds);scroll.autoresizingMask=[.width,.height];scroll.hasVerticalScroller=true
  text=NSTextView(frame:scroll.bounds);text.isRichText=false;text.isAutomaticQuoteSubstitutionEnabled=false;text.isAutomaticDashSubstitutionEnabled=false;text.isAutomaticTextReplacementEnabled=false;text.isAutomaticSpellingCorrectionEnabled=false;text.delegate=self
  scroll.documentView=text;window.contentView!.addSubview(scroll);window.makeKeyAndOrderFront(nil);window.makeFirstResponder(text);NSApplication.shared.activate(ignoringOtherApps:true)
  try? String(ProcessInfo.processInfo.processIdentifier).write(to:root.appendingPathComponent("target.pid"),atomically:true,encoding:.utf8)
  try? "".write(to:root.appendingPathComponent("received.txt"),atomically:true,encoding:.utf8)
 }
 func textDidChange(_ notification:Notification) {try? text.string.write(to:root.appendingPathComponent("received.txt"),atomically:true,encoding:.utf8)}
}
UserDefaults.standard.setVolatileDomain(["NSAutomaticPeriodSubstitutionEnabled":false],forName:UserDefaults.argumentDomain)
let app=NSApplication.shared;app.setActivationPolicy(.regular);let delegate=Delegate();app.delegate=delegate;app.run()
