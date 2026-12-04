# Install GhostKeys — macOS receiver

Published macOS receiver source version: **2.0.1**. The current working branch contains a local **2.1.0 test update**; no new GitHub package or release is published. GhostKeys is public under [Apache 2.0](LICENSE); keep [NOTICE](NOTICE) and [third-party notices](THIRD_PARTY_NOTICES.md) with redistributed copies.

## Requirements

macOS 12 or newer, Python 3.11+ with Tk, Git, an unlocked graphical session. Sender and receiver must reach each other over the network for SSH mode. A cable between two ordinary laptop USB host ports does not create a USB keyboard.

## Download and click

A signed, platform-tested click-to-install package for this role is **not yet available**. Use the terminal installation below. It creates a desktop/application-menu launcher that can be clicked for subsequent launches. Do not treat a source ZIP as a signed installer.

## Terminal installation

```sh
# Install Git and Python 3.11+ with Tk first (the installer can use Homebrew)
git clone --branch receiver-macos --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-receiver-macos
cd ghostkeys-receiver-macos
./install.sh
```

For the local 2.1.0 test update from this checkout, quit the running receiver, then run `./install.sh` here. The installer keeps the existing token and settings in their user configuration directory, refreshes the Applications launcher, and registers this checkout as the update source. Reopen GhostKeys Receiver from Applications. The local test version is newer than the published branch, so About → Update will leave it in place until a newer published version exists. Automatic update checks use published stable role tags only.

Run the installer as the desktop user who will run GhostKeys. Linux system package setup may ask for sudo; do not launch the finished app as root. Keep the checkout because current desktop in-app updates use its Git metadata.

## First launch and permissions

Open GhostKeys Receiver from Applications. Enable System Settings → Privacy & Security → Accessibility for the installed Python interpreter, then fully quit and reopen. Enable Remote Login for the intended SSH account. The configured SSH port records the service port; it does not alter macOS Remote Login.

In Receiver Settings, set the existing SSH service port, receiver listener port, and SSH username used for QR pairing. The QR icon opens a code containing only receiver IP, SSH username, and token. Copy/Refresh remain available, and the eye icon reveals or hides the token. Keep QR and token private. Click the Receiver oval to arm or disarm; click Network: Connected to disconnect the sender. Auto-disarm idle minutes defaults to 0 (off). A focus change ends the typing session before the next key; confirm the target before a new send.

## Update and troubleshooting

Open About → Check for updates, stop/disconnect and disarm the receiver if prompted, then fully Quit and reopen. The updater reads the macOS receiver branch from the official remote without changing the checkout's active branch. If an older installation reports that its source must be on `receiver-macos`, quit the receiver and run `./install.sh` from this 2.1.0 test checkout once. Public read access does not need GitHub authentication. Do not discard local edits or configuration to force an update.

- **Connection refused:** check the receiver IP, SSH service, firewall, TCP forwarding, receiver app, and matching ports.
- **No typing:** confirm the receiver is armed, the intended editor is focused, and required OS input permissions are granted.
- **Unexpected stop after a focus change:** inspect the destination, refocus the intended editor, and explicitly start a new send. Uncertain keystrokes are never replayed automatically.
- **No update dot:** confirm network access and the original role checkout; a dot appears only for a newer compatible published release.
- **Hidden window:** use the tray/menu-bar Show action or reopen the installed launcher.

See [README](README.md), [test evidence](TEST_REPORT.md), and [releases](https://github.com/indipranisha/GhostKeys/releases). Packaged Linux update, signed macOS/Windows installers, and physical Bluetooth validation remain release gates.
