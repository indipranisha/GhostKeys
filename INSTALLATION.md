# Debian/Ubuntu Linux Sender installation

## First installation

Install Git and GitHub CLI, and authenticate with an account allowed to read this private repository:

```sh
gh auth login
gh auth setup-git
```

On Debian/Ubuntu, `sudo apt update && sudo apt install -y git gh` installs the checkout tools. Use a graphical desktop and an account allowed to use sudo. Establish a temporary internet connection if necessary before installing drivers.

Clone only this role branch:

```sh
gh repo clone indipranisha/GhostKeys ssh-hid-keyboard-sender -- --branch sender-linux --depth 1
cd ssh-hid-keyboard-sender
```

Run the single installer command:

```sh
./install.sh
```

## Launch with a click

Double-click **GhostKeys Sender** on the Desktop. The application-menu entry also works. If your desktop asks, choose **Allow Launching** once for the Desktop shortcut. The installer attempts to mark it trusted; some desktop policies require that one graphical confirmation.

If an old launcher is missing, pull this branch and rerun the installer once. Everyday application use and future About updates do not require an open terminal.

## Update

Use **About → Check for updates**, then quit and reopen. The first upgrade from an older installation without Update requires `git pull --ff-only` followed by this branch's installer. Upgrade both endpoints to 2.0.0 before using sender Arm/Disarm. The sender rejects an older receiver that lacks remote controls.

## Configuration and troubleshooting

Settings live under `~/.config/ssh-hid-keyboard` (Windows: `%APPDATA%/ssh-hid-keyboard`). Receiver token: `receiver-token`; receiver ports: `receiver-settings.json`; sender preferences: `sender.json`; remembered secrets: OS credential store. Keep tokens private. Deleting the receiver token while it is quit rotates it on next launch; update sender Settings afterward.

Receiver Port is the application listener (default 8765); Local Port is the sender's forwarding socket; SSH Port is the OS SSH service (default 22). The sender manages its SSH tunnel; close an old manual tunnel if it occupies Local Port. “Connection refused” means check the SSH service/listener and matching ports. A changed SSH host key is rejected and must be investigated manually.

Receiver arming persists until explicit Disarm or Quit. An already-active-session error is distinct from Disarmed: stop or disconnect the sender before starting another session. No uncertain key acknowledgement is retried automatically; inspect the destination after a connection/input error.

For BCM4360 Wi-Fi, setup checks the `wl` driver and NetworkManager. If packages are installed but `bcma-pci-bridge` remains active, reboot and run `./setup.sh --check`. Debian places dkms under `/usr/sbin`; use `sudo dkms status`. The setup script enables the appropriate non-free package source when broadcom-sta-dkms has no candidate. Driver discovery cannot download packages without a working temporary network connection.

A graphical Secret Service keyring must be unlocked to remember credentials. If unavailable, uncheck Remember for a session-only connection; credentials are never silently saved as plaintext.

## GhostKeys 0.16.0 desktop changes

Quit sender/receiver is immediately to the right of About. Sender Minimize to tray is at the bottom right. Use **Show GhostKeys Sender/Receiver** in the tray/menu-bar menu to restore a hidden window, or open its Desktop/Application shortcut again: the existing instance is restored through authenticated local IPC. If a restorable tray is unavailable, minimize uses the taskbar/Dock rather than hiding the window.

During playback the current character is highlighted amber while in flight and teal after acknowledgement; previously acknowledged text stays pale green and the editor scrolls to follow it. Pausing retains that position. Highlights track the submitted text, including spaces, line breaks and Unicode; temporary typo/backspace events are represented by their intended character. Input errors do not mark uncertain characters as acknowledged.

Renaming preserves saved credentials/settings in the legacy `ssh-hid-keyboard` configuration directory. After updating, fully Quit the previous application, then reopen **GhostKeys** from the new Desktop/Application shortcut. See BRAND.md for the logo canvas and exact tagline.

## 2.0.0 acceptance

After updating, fully Quit old sender/receiver tray instances, then double-click the new GhostKeys launcher. Verify About shows **2.0.0**. Test Minimize, tray Show, right-click/menu-bar actions and shortcut reopening. Quit one endpoint and confirm the peer turns red/disconnected within 4 seconds (receiver quit) or 5 seconds (silent sender loss). A receiver left running may correctly show **Receiver: Armed** until you Disarm it. If there is no usable tray host, use the taskbar/Dock or reopen the shortcut. Install/update from the original role Git checkout; configuration and credential-store identifiers are preserved.

## Beta.1 fixes

About is a single window per application: repeated clicks restore/focus it, and closing it allows it to be opened again. Update still closes About before starting the update.

The sender displays a live **Words / Characters** count below its textbox. Words are whitespace-separated groups; characters include spaces and line breaks, exclude Tk's implicit final newline, and count Unicode code points. Counts follow typing, pasted text, cut, undo and clear.

For **Random pause interval (1–N chars)**, N is the maximum gap: each next pause is scheduled after a random 1 through N intended characters, with a duration inside the configured millisecond range. Fixed mode still pauses every N characters. Interval 0 disables pauses; the live timing summary also identifies a zero duration. Pauses happen between complete corrected-character operations, never between a wrong letter and its Backspace correction. Mistake decisions and pause scheduling use independent randomness. The sender shows a millisecond pause countdown; Pause/Resume preserves the remaining wait. No extra pause occurs after the final character.

## 2.0.0 controls and transfer totals

On the receiver, hover the icon buttons for **Copy token** or **Refresh token**. Refresh saves a new token and disconnects the current sender; old tokens immediately stop authenticating. Share the new token privately, update sender Settings and reconnect explicitly. Receiver **Disconnect** also ends input/ownership but preserves manual arming. The receiver never initiates a connection. Minimize to tray is at the bottom right.

Status appears only in the top connection row: green **SSH: Connected / Receiver: Armed**, red **SSH: Disconnected / Receiver: Disarmed**, or grey **Receiver: Unavailable** when the sender cannot verify the receiver. A receiver left running can remain Armed while SSH is Disconnected. Every application button has a tooltip and readable disabled/pressed colors. IP/port details below contain no duplicate connection-state text.

Both endpoints show transferred **words, characters, UTF-8 bytes and bytes/second** with the connection details. These are receiver-applied intended characters: a corrected letter counts once, spaces/Returns count as characters, and temporary mistake/Backspace keystrokes are excluded. Words are separated by whitespace, including across multiple sends in the same connection. Last totals remain after disconnect, reset on a new sender connection or app restart, and are not stored to disk. The sender requires the 1.1 receiver's transfer-statistics capability; upgrade both endpoints.

The private repository is now **indipranisha/GhostKeys**, with the same five role branches and GhostKeys logo in the README. Original official URLs redirect on GitHub; the new updater accepts and migrates old official origins while preserving config/credential directories. Existing in-app updates can fetch through the redirect; fully Quit/reopen afterward. For a manual checkout update, use `git remote set-url origin https://github.com/indipranisha/GhostKeys.git`, `git pull --ff-only`, then rerun this branch's installer. See UI_DESIGN.md for the status design canvas.

## Simple OS tooltips

Tooltips use native **AppKit** help on macOS and standard **Windows tooltip controls** on Windows, so the OS supplies their font, colors, positioning and hover behavior. Linux uses a small plain Tk/X-resource box with TkTooltipFont and a thin border. If native integration is unavailable, the same plain fallback uses semantic system colors on macOS/Windows. There is no custom navy tooltip card, icon or balloon. Help appears on mouse hover; keyboard focus alone does not open a popup.

After About → Check for updates, fully Quit the app (including the tray) and reopen it to load the new tooltip implementation. Existing settings and tokens are retained.

## Upgrade to 2.0.0

On each machine choose **About → Check for updates**, then fully **Quit** its old app/tray instance and reopen the Desktop/Application shortcut. Confirm version **2.0.0** in About. If upgrading manually, pull only that machine's existing role branch with `git pull --ff-only` and rerun its installer. Saved tokens, credentials and configuration paths are preserved.

Sender SSH forwarding recovery: launch the receiver first, match Receiver Port in both Settings dialogs, and use the OS SSH service's actual SSH Port. If forwarding is refused, verify TCP forwarding is allowed for that SSH account. Reconnect after resolving the cause; inspect the destination before starting text again, since an input acknowledgement may have been lost. The update handles channel failure and cleanup, but cannot repair the remote SSH service or network automatically.

## IPv4-only sender settings

Version **2.0.0** always resolves/connects to the receiver over IPv4. Enter the receiver's IPv4 address in Settings. An old IPv6 destination must be replaced with the receiver's IPv4 address; old IP-family/sender-address preferences no longer control connections. Receiver token is above the Local Port / Receiver Port row. Save and Cancel retain their existing behavior. After updating, fully Quit/reopen and confirm **2.0.0** in About.

## Stable 2.0.0

Version 2.0.0 is the stable UI refinement with 6px preference tabs and 4px action buttons. Update both endpoints, fully Quit/reopen, and confirm **2.0.0** in About. Saved settings, OS-protected credentials and role-specific installers are retained. The release includes a source archive for each role and verification.json with its exact tested commit and source tree.

## Corner styling in 2.0.0

Timing/Humanise tabs use a fixed **6px** corner radius. Action buttons throughout the sender and receiver use a fixed **4px** radius, including toolbar, connection, token-icon, Settings, About, Quit and tray-minimize buttons. Existing colors, icons, labels, keyboard focus, disabled states and actions are retained.

For automatic update dots and the two-second logo launcher, update and fully Quit/reopen. New installations bundle `launch.py` and `update_check.py`; existing private Git credentials authorize checks. Android installation instructions live exclusively on `sender-android`.

## Migration to 2.0.0

Desktop roles require **Python 3.11+ with Tk** for patched Pillow 13. Existing Python 3.11/3.13 installations can use About → Check for updates, then fully Quit/reopen. On Python 3.10, install a supported interpreter first, Quit the app, back up and rename only its `.venv` directory, then rerun the original role installer. Keep the surrounding app directory, source checkout and OS credential store: tokens, protected credentials and settings live outside `.venv`. Installers refuse to overwrite an installation whose existing virtual environment is too old. A 1.3.x updater may report dependency installation failure until this manual interpreter migration is completed; it does not replace the installed application files on that failure. macOS may require Accessibility approval for the new interpreter.

The release pins the audited dependency versions in `requirements-constraints.txt`; installers and updates refresh the dependency graph to those versions. The desktop sender now uses Paramiko 5.1+; the SSH server must support modern signatures such as Ed25519 or RSA-SHA2. Upgrade a legacy RSA/SHA-1-only server. The GhostKeys receiver protocol is unchanged and 1.3.1 peers remain wire-compatible. Android still supports Android 8.0+ (API 26). The signed Android 2.0.0 APK installs over the official 1.3.1 APK without uninstalling.

The stable [2.0.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.0.0) provides the signed Android APK, separate role source archives, checksums and exact CI/security/upgrade evidence. Physical all-device certification and an unlimited soak test are outside the acceptance matrix.
