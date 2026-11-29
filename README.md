# SSH HID Keyboard — Linux sender

Version 0.11.0. This branch contains only the Linux sender. On a different machine, install one receiver branch: [Windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-windows), [macOS](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-macos), or [Linux X11](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-linux).

1. On Debian/Ubuntu with a graphical desktop, establish internet access. Install Git and GitHub CLI: `sudo apt update && sudo apt install -y git gh`.
2. Run `gh auth login` with an account that can read this private repository.
3. Clone this branch: `gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard-sender -- --branch sender-linux --depth 1`.
4. Run `cd ssh-hid-keyboard-sender && ./install.sh`. It installs Python, Tk, SSH and network packages, then places the launcher at `~/.local/bin/ssh-hid-keyboard`. A temporary connection is needed if the internal network driver is missing.
   If you previously saw `broadcom-sta-dkms has no installation candidate`, run `git pull --ff-only` in this folder and rerun `./install.sh`. The setup now enables Debian's `non-free` package component when that driver has no candidate.
5. Run `./setup.sh --check`, then start `~/.local/bin/ssh-hid-keyboard`.
   On a BCM4360 machine, `./setup.sh --check` also verifies that the Wi-Fi card is using `wl` and appears in NetworkManager. If packages are installed but it still uses `bcma-pci-bridge`, reboot with the temporary network connection attached and check again. Debian places `dkms` in `/usr/sbin`; use `sudo dkms status` if plain `dkms status` says command not found.
6. On the receiver machine, start its SSH server and its receiver app. Follow that branch's README to arm it and obtain its token.
7. Double-click the installed sender shortcut. Open Settings, enter the SSH connection fields and receiver token, save, then click Connect. The app creates the SSH tunnel itself.
8. Arm the receiver, paste text in the sender, click Start, and focus the receiver destination during the countdown.

The sender uses the same protocol with all three receivers. It preserves spaces and line breaks as keyboard events. The receiving application's editing behavior can still affect the result. The USB connector does not make the sender a physical HID keyboard.

## Version 0.10.0

This pre-1.0 minor release adds connection management and desktop integration. All five role branches use the same 0.10 protocol; upgrade both endpoints together. Existing manual-tunnel senders from 0.9 are incompatible with this receiver protocol.

Run the existing installer again to install Paramiko and keyring into the application virtual environment and create Desktop/application-menu shortcuts. On Linux a graphical Secret Service keyring must be available and unlocked to remember credentials. Windows uses its credential store. If storage is unavailable, uncheck Remember to use credentials for this run only. Passwords and tokens are not stored in JSON.

1. Double-click SSH HID Keyboard Sender, then open Settings.
2. Enter receiver hostname/IP, SSH port (22), username, password or private-key path, receiver port (8765), local tunnel port (8765), and the receiver token shared privately. The password field also accepts an encrypted key's passphrase. SSH agent/default keys are supported.
3. Save. Config is in `%APPDATA%/ssh-hid-keyboard/sender.json` on Windows or `~/.config/ssh-hid-keyboard/sender.json` on Linux. Secrets are referenced by username/host/SSH port in the OS credential store. The app also keeps its verified SSH host keys there in `known_hosts`.
4. Close any manually started tunnel using the same local port. Click Connect. For a new SSH host, compare its SHA256 fingerprint with the host's key before accepting. A changed key is rejected. Password and token are both required when password authentication is used: the token authenticates the receiver application; SSH authenticates and encrypts network transport.
5. Arm the receiver and focus the destination. Paste text on sender, select timing, then Start. Speeds are 1–400 WPM (five characters per word); network and input latency may reduce actual speed. Countdown and pause bounds are milliseconds. Choose fixed every N characters or random pauses with probability 1/N per character (N=0 disables pauses).
6. Pause stops before the next character and freezes any remaining wait. Start / Resume continues the same text and session. A key already in flight may finish. Stop ends the session; a subsequent fresh Start begins at the start of the text. Disconnect or a network error ends playback without retrying uncertain keystrokes.

The bottom status shows authenticated Connected/Disconnected, acknowledged text bytes per second, receiver host/IP, reported machine MAC, SSH username/port and both forwarding ports. A heartbeat detects a failed connection; no automatic replay occurs. Timing is validated when starting and saved with Settings → Save.

Machine MAC/IP metadata describes a reported host adapter/address, not necessarily the interface used for the SSH route. A routed SSH connection cannot discover the remote link's MAC address. Throughput measures accepted UTF-8 text bytes, excluding SSH/HTTP overhead. Display refresh/heartbeat is about one second.

This application injects OS keyboard events (including distinct Space and Return events). It does not enumerate as a USB HID peripheral and cannot operate in firmware/UEFI or secure login screens. Laptop USB connector shape (USB-B versus USB-C) does not establish USB device-mode capability.

Validation: `python -m unittest discover -p 'test_*.py'` tests the role's protocol/playback behavior using simulated input. Native typing, credential-store integration, tray appearance and platform installers also require a smoke test on each target OS; a passing simulated test does not establish native OS compatibility.

## Updating from the app (0.11.0)

After installing this release once, click **Update** in the application. Stop and disconnect first; on the receiver, also disarm it. The update runs in the background, then tells you to quit and reopen the application. Keep the original Git checkout at its original path: the installer records it in `update-source.json` beside the installed app.

The button fetches and fast-forwards only this installation's role branch from the private repository, validates Python syntax, installs Python requirements into the existing environment, replaces application files and refreshes the desktop launcher. It preserves saved settings, OS credentials and the receiver token. It rejects a different origin, wrong branch, dirty checkout or divergent/local commits. Errors leave the source checkout available for inspection; launcher-install failure restores application files. Dependency changes cannot be rolled back automatically.

Git and access to the private repository must remain available. Authenticate beforehand with `gh auth login` and `gh auth setup-git` for HTTPS, or configure SSH keys for an SSH origin. Updates do not display terminal password prompts. If access fails, fix authentication in a terminal and retry. If the source folder was moved, rerun this branch's installer from its new location. System packages, drivers, OS permissions and SSH-service setup remain installer tasks; the Update button does not request administrator access.

To enable the button on a 0.10 installation, run `git pull --ff-only` and rerun this branch's installer once. Upgrade both endpoints together when the minor protocol version changes; 0.11 retains the 0.10 connection protocol.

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
