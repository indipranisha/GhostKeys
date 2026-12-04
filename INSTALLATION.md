# Install GhostKeys — Windows sender

Published desktop source version: **2.0.0**. The current working branch contains unreleased changes; no new package or release is published. GhostKeys is public under [Apache 2.0](LICENSE); keep [NOTICE](NOTICE) and [third-party notices](THIRD_PARTY_NOTICES.md) with redistributed copies.

## Requirements

Windows 10/11, Python 3.11+ with Tcl/Tk, Git, PowerShell. Sender and receiver must reach each other over the network for SSH mode. A cable between two ordinary laptop USB host ports does not create a USB keyboard.

## Download and click

A signed, platform-tested click-to-install package for this role is **not yet available**. Use the terminal installation below. It creates a desktop/application-menu launcher that can be clicked for subsequent launches. Do not treat a source ZIP as a signed installer.

## Terminal installation

```powershell
# Install Git and Python 3.11+ with Tcl/Tk from their official installers first
git clone --branch sender-windows --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-sender-windows
cd ghostkeys-sender-windows
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
```

Run the installer as the desktop user who will run GhostKeys. Linux system package setup may ask for sudo; do not launch the finished app as root. Keep the checkout because current desktop in-app updates use its Git metadata.

## First launch and permissions

Launch GhostKeys Sender from Start Menu. Use the normal signed-in account. Windows Credential Manager protects remembered SSH credentials.

In Sender Settings, enter the receiver IPv4 address, SSH username, password or key, token, and matching ports. Verify the receiver SSH host fingerprint before trusting it. Desktop senders still use manual setup; QR import in this working change is Android-only.

## Update and troubleshooting

Open About → Check for updates, stop/disconnect and disarm the receiver if prompted, then fully Quit and reopen. If an older checkout lacks the updater, use `git pull --ff-only` from this role branch and rerun its installer. Public read access does not need GitHub authentication. Do not discard local edits or configuration to force an update.

- **Connection refused:** check the receiver IP, SSH service, firewall, TCP forwarding, receiver app, and matching ports.
- **No typing:** confirm the receiver is armed, the intended editor is focused, and required OS input permissions are granted.
- **Unexpected stop after a focus change:** inspect the destination, refocus the intended editor, and explicitly start a new send. Uncertain keystrokes are never replayed automatically.
- **No update dot:** confirm network access and the original role checkout; a dot appears only for a newer compatible published release.
- **Hidden window:** use the tray/menu-bar Show action or reopen the installed launcher.

See [README](README.md), [test evidence](TEST_REPORT.md), and [releases](https://github.com/indipranisha/GhostKeys/releases). Packaged Linux update, signed macOS/Windows installers, and physical Bluetooth validation remain release gates.
