# Install GhostKeys — Windows receiver

Published desktop source version: **2.1.0**. GhostKeys is public under [Apache 2.0](LICENSE); retain [NOTICE](NOTICE) and [third-party notices](THIRD_PARTY_NOTICES.md) when redistributing.

## Requirements

Windows 10/11, Python 3.11+ with Tcl/Tk, Git, PowerShell. Sender and receiver must reach each other over the network for SSH mode. A cable between two ordinary laptop USB host ports does not create a USB keyboard.

## Download and click

Download **GhostKeys-2.1.0-receiver-windows-source.zip** from the [2.1.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.1.0), compare its SHA256 with the release checksums, and extract the full archive. Double-click **Install GhostKeys Receiver.cmd**. The wrapper requests administrator approval, clones or updates the official stable role checkout into your local app data, and runs the role installer. Git and network access are required. Keep the managed checkout for in-app updates. This source wrapper is not a signed native installer.

## Terminal installation

```powershell
# Install Git and Python 3.11+ with Tcl/Tk from their official installers first
git clone --branch receiver-windows --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-receiver-windows
cd ghostkeys-receiver-windows
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
```

Run the installer in an elevated PowerShell session for the Windows user who will run GhostKeys. Close that session and launch the finished app as the normal signed-in desktop user. Keep the checkout because current desktop in-app updates use its Git metadata.

## First launch and permissions

Launch GhostKeys Receiver from Start Menu. Enable OpenSSH Server and TCP forwarding for the intended user. Run in the unlocked desktop session; elevated or secure desktops may reject injected keys.

In Receiver Settings, set the existing SSH service port, receiver listener port, and SSH username used for QR pairing. QR contains only receiver IP, SSH username, and token. Copy/Refresh remain available. Keep QR and token private. Arm explicitly and use Disarm to halt input. Auto-disarm idle minutes defaults to 0 (off). A focus change ends the typing session before the next key; confirm the target before a new send.

## Update and troubleshooting

Open About → Check for updates, stop/disconnect and disarm the receiver if prompted, then fully Quit and reopen. If an older checkout lacks the updater, use `git pull --ff-only` from this role branch and rerun its installer. Public read access does not need GitHub authentication. Do not discard local edits or configuration to force an update.

- **Connection refused:** check the receiver IP, SSH service, firewall, TCP forwarding, receiver app, and matching ports.
- **No typing:** confirm the receiver is armed, the intended editor is focused, and required OS input permissions are granted.
- **Unexpected stop after a focus change:** inspect the destination, refocus the intended editor, and explicitly start a new send. Uncertain keystrokes are never replayed automatically.
- **No update dot:** confirm network access and the original role checkout; a dot appears only for a newer compatible published release.
- **Hidden window:** use the tray/menu-bar Show action or reopen the installed launcher.

See [README](README.md), [test evidence](TEST_REPORT.md), and [releases](https://github.com/indipranisha/GhostKeys/releases). A signed native Windows installer and device-specific testing remain outside this source release.

## Humanised batch upgrade

Update the role-specific sender and receiver from their respective branches and restart/reconnect both. Choose Batch in typing preferences, then set 2–64 characters. Configure Humanise in Character mode before switching to Batch; the values remain active. See [protocol and usage](BATCH_PROTOCOL.md) and [iOS hardware status](IOS_HARDWARE_TESTING.md).
