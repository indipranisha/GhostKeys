# GhostKeys 0.16.0 verification

Stable release tags are published only after every role commit passes its native-OS CI checks. The release notes contain immutable run URLs; role workflow badges in the repository show the latest branch status.

## Functional and stability checks

- Authenticated receiver ownership and remote Arm/Disarm; no automatic disarming on completion, Stop, focus change, Escape, disconnect or expiry.
- Exact spaces/Returns, native Backspace corrections, pause/resume, WPM/millisecond validation, safe handling of uncertain acknowledgements.
- Live current-character/acknowledged-prefix highlighting; Unicode and newline positions; failed acknowledgements do not advance sent highlighting.
- Single instance per role, authenticated local Show requests on shortcut relaunch, lock release/restart, and independent sender/receiver instances.
- Tray fallback when no restorable host exists; explicit taskbar fallback, native Mac menu Show, and sender event routing.
- Receiver port persistence, live rebind and collision rollback; config/secret separation; Git updater/rollback and legacy updater-compatible embedded branding.
- Fresh connection identities, ordered state revisions, graceful Quit and UI-thread image cleanup. Repeated-session tests cover 30 sessions per receiver suite; this is bounded regression coverage, not a days-long endurance test.

## Native UI/UX and usability walkthrough

On the development Mac, both rendered windows were inspected with the new GhostKeys logo, exact About tagline, labeled action images, header Quit controls and bottom-right sender minimization. The native Mac tray menu was invoked to restore a withdrawn window. A receiver IPC Show request also restored its hidden window. Settings, About-only Update, clipboard actions and native application-link launches passed.

The sender's highlight checks cover in-flight versus acknowledged state, emoji, repeated spaces and line breaks. A real-mainloop restored sender window was captured and inspected with a highlighted prefix. The initial screenshot taken too early after restoration was a blank compositor frame; the settled real-mainloop capture rendered correctly.

The prior complete local SSH-to-native-Mac input test remains applicable to the unchanged transport/typing protocol: verified SSH tunnel, token auth, remote Arm, native text/Space/Return/Backspace, pause/resume, persistent arming and remote Disarm. CI includes actual Linux X11 input and isolated Windows input when foregrounding is available, plus native application-link tests.

This was a developer task walkthrough, not an external participant usability study. Native Windows/Linux tray-menu interaction and desktop-specific policies still require target-machine acceptance; unsupported tray hosts fall back to the taskbar and shortcut relaunch remains available.

## Issues fixed during this release

- Native Mac tray integration now exposes an explicit, enabled Show command; relaunching a shortcut restores the existing instance instead of colliding with its listening port.
- Older file-list updaters could omit newly named logo files. The brand is also embedded in a Python module and the launcher regenerates platform icons, preserving upgrade compatibility.
- Tk images could be collected by a worker after closing windows. Root/dialog image caches now dispose Tcl image handles on UI-thread destruction.
- Tk text character arithmetic differed on Mac versus Windows/Linux for emoji. Highlights now use canonical line/column indices and are tested on each platform.

## Scope

Supported receiver contexts remain macOS with Accessibility permission, Linux X11, and interactive Windows desktops. Secure/elevated desktops, Linux Wayland and firmware/UEFI input are outside scope. OS driver/package installation, physical hardware, keyboard-layout effects and target-editor autocorrect require acceptance on that destination. A stable tag covers recorded checks rather than every possible desktop configuration.

## Brand provenance

The logo was generated once through the requested AI Graphic Design/Superdesign workflow in the user-selected multicolor ghost-and-keyboard direction. The exact tagline was corrected through an editable HTML revision, and the returned inline SVG was rendered directly for PNG/ICO/ICNS assets. See BRAND.md and ICON_SOURCES.json. Saved credentials and legacy configuration identifiers are intentionally preserved.
