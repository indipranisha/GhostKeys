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

## Updating from the app (0.11.0)

After installing this release once, click **Update** in the application. Stop and disconnect first; on the receiver, also disarm it. The update runs in the background, then tells you to quit and reopen the application. Keep the original Git checkout at its original path: the installer records it in `update-source.json` beside the installed app.

The button fetches and fast-forwards only this installation's role branch from the private repository, validates Python syntax, installs Python requirements into the existing environment, replaces application files and refreshes the desktop launcher. It preserves saved settings, OS credentials and the receiver token. It rejects a different origin, wrong branch, dirty checkout or divergent/local commits. Errors leave the source checkout available for inspection; launcher-install failure restores application files. Dependency changes cannot be rolled back automatically.

Git and access to the private repository must remain available. Authenticate beforehand with `gh auth login` and `gh auth setup-git` for HTTPS, or configure SSH keys for an SSH origin. Updates do not display terminal password prompts. If access fails, fix authentication in a terminal and retry. If the source folder was moved, rerun this branch's installer from its new location. System packages, drivers, OS permissions and SSH-service setup remain installer tasks; the Update button does not request administrator access.

To enable the button on a 0.10 installation, run `git pull --ff-only` and rerun this branch's installer once. Upgrade both endpoints together when the minor protocol version changes; 0.11 retains the 0.10 connection protocol.

Version 0.11.1 adds **Copy Token** beside the receiver token field. Click it to place the token on the system clipboard; the window confirms when copied.

## Version 0.12.0 — desktop experience

The sender has separate connection, editor, timing and playback areas. Text and settings fields support Cut/Copy/Paste/Select All, Ctrl shortcuts on Windows/Linux, Command shortcuts on macOS, and right-click menus. The editor also has visible clipboard buttons and Undo. During playback the text snapshot is locked against edits; copying remains available. Stop playback to edit or replace it.

The receiver now keeps its armed state across sends, sender Stop, reconnects, connection expiry, focus changes and Escape. Only clicking **Disarm** (or the tray's explicit Disarm action) disarms a running receiver. Input follows the currently focused application. Disconnect ends the active session without changing arming; reconnect and start a new session to send again. The app starts disarmed when launched. Quit exits the receiver.

Both applications include an About dialog with the version, repository URL, and developer credit: Progressive Prateek (@indipranisha). Installers include the shared UI module; the in-app updater installs it automatically. Upgrade both endpoints to get this behavior. This section supersedes the earlier automatic-disarm descriptions above.

## Version 0.13.0

Select IPv4 or IPv6 in sender Settings. A hostname entered there is resolved to the selected IP version when saved; the saved host is an IP address. Connection details show **Sender IP**, **Receiver IP**, **Local Port**, **Receiver Port**, and **SSH Port**, without MAC addresses or usernames. Live addresses come from the SSH socket; before a connection, an address may be unavailable. Green/red dots indicate connected/disconnected SSH; green state tags explicitly say Armed or Disarmed, independently of connection status.

Pause bounds and countdown use whole milliseconds. Optional **Correct typing mistakes** adds a configurable percentage (0–100) of corrected ASCII-letter typos. The receiver emits wrong letter → Backspace → intended letter as one operation. Spaces, Returns and other Unicode are not intentionally mistyped. Pause/Stop take effect between operations; an in-flight correction finishes. If a network/input failure interrupts acknowledgement, input is never retried automatically—inspect the destination. Target applications with autocorrect may change results.

Arming remains set until manual Disarm (button or tray) or Quit; session completion, Stop, Escape, focus changes and connection expiry do not clear it. An active-session error is distinct from a Disarmed error. Update both endpoints to 0.13 and **Quit receiver**, including the tray instance, then reopen it. The sender checks capabilities to reject older running receivers and displays the running receiver version. Each app launch starts disarmed.

## Version 0.14.0

**About → Check for updates** replaces the main-window Update button on sender and receiver. Both windows use a compact teal/navy card layout inspired by the supplied Shipment Dashboard XD preview. Sender preferences have Timing and Mistakes tabs, and connection details remain in a compact two-line summary.

Receiver **Settings** stores Receiver Port and SSH Port in `receiver-settings.json` beside the token under the user's configuration folder. Disconnect the sender and manually Disarm before saving port changes. Receiver Port rebinds immediately to a new loopback listener; an occupied/invalid port leaves the original listener and settings intact. Match the new Receiver Port in sender Settings. SSH Port is a record of the existing OS SSH service port: changing this field does not reconfigure sshd or the firewall. Configure the OS SSH service separately, and match its port on both apps. The sender's Local Port belongs to its forwarding socket and is configured on the sender. An explicit `--port` command-line option overrides the saved receiver listening port for that launch.

Arming semantics and authentication are unchanged. Native Windows/Linux installers and UI still require validation on those operating systems.
