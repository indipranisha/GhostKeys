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
gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard-sender -- --branch sender-linux --depth 1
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

Use **About → Check for updates**, then quit and reopen. The first upgrade from an older installation without Update requires `git pull --ff-only` followed by this branch's installer. Upgrade both endpoints to 1.0.0-beta.1 before using sender Arm/Disarm. The sender rejects an older receiver that lacks remote controls.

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

## 1.0.0-beta.1 acceptance

After updating, fully Quit old sender/receiver tray instances, then double-click the new GhostKeys launcher. Verify About shows **1.0.0-beta.1**. Test Minimize, tray Show, right-click/menu-bar actions and shortcut reopening. Quit one endpoint and confirm the peer turns red/disconnected within 4 seconds (receiver quit) or 5 seconds (silent sender loss). A receiver left running may correctly show **Armed · no sender** until you Disarm it. If there is no usable tray host, use the taskbar/Dock or reopen the shortcut. Install/update from the original role Git checkout; configuration and credential-store identifiers are preserved.

## Beta.1 fixes

About is a single window per application: repeated clicks restore/focus it, and closing it allows it to be opened again. Update still closes About before starting the update.

The sender displays a live **Words / Characters** count below its textbox. Words are whitespace-separated groups; characters include spaces and line breaks, exclude Tk's implicit final newline, and count Unicode code points. Counts follow typing, pasted text, cut, undo and clear.

For **Random pause interval (1–N chars)**, N is the maximum gap: each next pause is scheduled after a random 1 through N intended characters, with a duration inside the configured millisecond range. Fixed mode still pauses every N characters. Interval 0 disables pauses; the live timing summary also identifies a zero duration. Pauses happen between complete corrected-character operations, never between a wrong letter and its Backspace correction. Mistake decisions and pause scheduling use independent randomness. The sender shows a millisecond pause countdown; Pause/Resume preserves the remaining wait. No extra pause occurs after the final character.
