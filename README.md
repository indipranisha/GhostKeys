# SSH HID Keyboard — Windows receiver

This branch contains only the Windows receiver. Install [sender-linux](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-linux) or [sender-windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-windows) on another machine.

1. Install [Python 3.10+ with Tk](https://www.python.org/downloads/windows/), [Git for Windows](https://git-scm.com/download/win), and [GitHub CLI](https://cli.github.com/). Run `gh auth login` with access to this private repository.
2. Open PowerShell as Administrator. Clone this branch, allow scripts in this process, then install:

   ```powershell
   gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard-receiver -- --branch receiver-windows --depth 1
   cd ssh-hid-keyboard-receiver
   Set-ExecutionPolicy -Scope Process Bypass -Force
   .\install.ps1
   ```

3. The installer enables the Windows OpenSSH Server and creates a launcher. If Windows Defender Firewall does not already allow OpenSSH Server on your private LAN, enable its inbound rule in Windows Security. Use a Windows account permitted to sign in through SSH. Note its username (`whoami`) and the computer's LAN address (`ipconfig`).
4. In a normal PowerShell window on the receiver's interactive desktop, double-click the receiver Desktop or Start Menu shortcut (or use the full launcher path printed by the installer). Keep it open. Locking the desktop or using a noninteractive session prevents typing into applications.
5. In sender Settings, save the SSH connection and token, then click Connect to create the tunnel.
6. Click **Arm receiver**, copy its token into the sender, and focus a safe plain-text field during the sender countdown. Changing the foreground window during a session disarms the receiver. Use **STOP / Disarm** or hold Escape on Windows to stop.

The receiver binds to `127.0.0.1:8765`, and SSH carries the encrypted connection. Arming has no timer; it ends when you stop, quit the app, press Escape, change the foreground window during a session, disconnect, or complete a send. Spaces and Returns use Windows key events; other characters use Windows Unicode input events. Elevated apps, secure desktops and some games may reject input from a normal receiver process. This is not a physical USB HID device.

## Version 0.10.0

This pre-1.0 minor release adds connection management and desktop integration. All five role branches use the same 0.10 protocol; upgrade both endpoints together. Existing manual-tunnel senders from 0.9 are incompatible with this receiver protocol.

Update an existing installation with `git pull --ff-only` and rerun this branch’s installer. Upgrade sender and receiver together. Double-click SSH HID Keyboard Receiver: macOS installs an application in `/Applications` when writable, otherwise `~/Applications`; Windows creates Desktop and Start Menu shortcuts; Linux creates Desktop and application-menu launchers (the desktop may ask you to allow launching once).

The receiver's token persists in `~/.config/ssh-hid-keyboard/receiver-token` (Windows: `%APPDATA%/ssh-hid-keyboard/receiver-token`). Share it privately in sender Settings. To rotate it, quit the receiver, delete that file, and relaunch; update sender Settings. The receiver only listens on loopback. Enable the OS SSH server and connect using the sender's built-in SSH tunnel. On macOS grant Accessibility to the receiver Python executable when prompted; on Linux use an X11 desktop; Windows requires an interactive desktop and cannot type into secure desktops or higher-privilege apps.

Arm locally, then focus the destination. Arming has no countdown or expiry. Stop, Escape, focus change during typing, sender Stop/completion, disconnect, or a lost sender heartbeat disarms it. Only one authenticated sender is admitted at a time. A connection lost without a clean disconnect expires after eight seconds. A paused sender maintains heartbeat; Resume continues the same session.

Minimize to tray and closing the window hide it while keeping the receiver available. The tray menu has Show, Stop / Disarm and Quit. If no tray is available, the window minimizes to the taskbar/Dock instead. Use Quit receiver to exit explicitly. Tray support depends on the desktop exposing a tray/status area.

The receiver shows Connected/Disconnected, text bytes per second, sender-reported hostname/IP/machine MAC, SSH username/port, local forwarding port and receiver port. Secret credentials are never displayed or transmitted as metadata.

Machine MAC/IP metadata describes a reported host adapter/address, not necessarily the interface used for the SSH route. A routed SSH connection cannot discover the remote link's MAC address. Throughput measures accepted UTF-8 text bytes, excluding SSH/HTTP overhead. Display refresh/heartbeat is about one second.

This application injects OS keyboard events (including distinct Space and Return events). It does not enumerate as a USB HID peripheral and cannot operate in firmware/UEFI or secure login screens. Laptop USB connector shape (USB-B versus USB-C) does not establish USB device-mode capability.

Validation: `python -m unittest discover -p 'test_*.py'` tests the role's protocol/playback behavior using simulated input. Native typing, credential-store integration, tray appearance and platform installers also require a smoke test on each target OS; a passing simulated test does not establish native OS compatibility.
