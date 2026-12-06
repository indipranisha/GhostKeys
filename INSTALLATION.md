# Install GhostKeys — Linux receiver

This guide covers Linux receiver source version **2.1.0**. Check [GitHub releases](https://github.com/indipranisha/GhostKeys/releases) for the latest published build. GhostKeys is public under [Apache 2.0](LICENSE); keep [NOTICE](NOTICE) and [third-party notices](THIRD_PARTY_NOTICES.md) with redistributed copies.

## Requirements

Debian 13 or supported Debian/Ubuntu graphical X11 desktop, Python 3.11+ with Tk, Git, xdotool. Sender and receiver must reach each other over the network for SSH mode. A cable between two ordinary laptop USB host ports does not create a USB keyboard.

## Download and click

A signed, platform-tested click-to-install package for this role is **not yet available**. Use the terminal installation below. It creates a desktop/application-menu launcher that can be clicked for subsequent launches. Do not treat a source ZIP as a signed installer.

## Terminal installation

```sh
sudo apt update && sudo apt install -y git
git clone --branch receiver-linux --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-receiver-linux
cd ghostkeys-receiver-linux
./install.sh
```

Run the installer as the desktop user who will run GhostKeys. Linux system package setup may ask for sudo; do not launch the finished app as root. Keep the checkout because current desktop in-app updates use its Git metadata.

## First launch and permissions

Launch GhostKeys Receiver from the application menu. Use an X11 session; Wayland input injection is unsupported. Enable an SSH server, TCP forwarding, and firewall access only for the intended sender.

In Receiver Settings, set the existing SSH service port, receiver listener port, and SSH username used for QR pairing. QR contains only receiver IP, SSH username, and token. Copy/Refresh remain available. Keep QR and token private. Arm explicitly and use Disarm to halt input. Auto-disarm idle minutes defaults to 0 (off). A focus change ends the typing session before the next key; confirm the target before a new send.

## Update and troubleshooting

Open About → Check for updates, stop/disconnect and disarm the receiver if prompted, then fully Quit and reopen. If an older checkout lacks the updater, use `git pull --ff-only` from this role branch and rerun its installer. Public read access does not need GitHub authentication. Do not discard local edits or configuration to force an update.

- **Connection refused:** check the receiver IP, SSH service, firewall, TCP forwarding, receiver app, and matching ports.
- **No typing:** confirm the receiver is armed, the intended editor is focused, and required OS input permissions are granted.
- **Unexpected stop after a focus change:** inspect the destination, refocus the intended editor, and explicitly start a new send. Uncertain keystrokes are never replayed automatically.
- **No update dot:** confirm network access and the original role checkout; a dot appears only for a newer compatible published release.
- **Hidden window:** use the tray/menu-bar Show action or reopen the installed launcher.

See [README](README.md), [test evidence](TEST_REPORT.md), and [releases](https://github.com/indipranisha/GhostKeys/releases). Packaged Linux update, signed macOS/Windows installers, and physical Bluetooth validation remain release gates.

## Humanised batch upgrade

Update the role-specific sender and receiver from their respective branches and restart/reconnect both. Choose Batch in typing preferences, then set 2–64 characters. Configure Humanise in Character mode before switching to Batch; the values remain active. See [protocol and usage](BATCH_PROTOCOL.md) and [iOS hardware status](IOS_HARDWARE_TESTING.md).
