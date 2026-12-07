# Install GhostKeys — Linux sender

This guide covers Linux sender source version **2.3.1**. Check [GitHub releases](https://github.com/indipranisha/GhostKeys/releases) for the latest published build. GhostKeys is public under [Apache 2.0](LICENSE); keep [NOTICE](NOTICE) and [third-party notices](THIRD_PARTY_NOTICES.md) with redistributed copies.

## Requirements

Debian 13 or supported Debian/Ubuntu graphical desktop, Python 3.11+ with Tk, Git. Sender and receiver must reach each other over the network for SSH mode. A cable between two ordinary laptop USB host ports does not create a USB keyboard.

## Download and click

A signed, platform-tested click-to-install package for this role is **not yet available**. Use the terminal installation below. It creates a desktop/application-menu launcher that can be clicked for subsequent launches. Do not treat a source ZIP as a signed installer.

## Terminal installation

```sh
sudo apt update && sudo apt install -y git
git clone --branch sender-linux --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-sender-linux
cd ghostkeys-sender-linux
./install.sh
```

Run the installer as the desktop user who will run GhostKeys. Linux system package setup may ask for sudo; do not launch the finished app as root. Keep the checkout because current desktop in-app updates use its Git metadata.

## First launch and permissions

Launch GhostKeys Sender from the application menu. Unlock the Secret Service keyring to remember SSH credentials; otherwise use session-only credentials.

In Sender Settings, enter the receiver IPv4 address, SSH username, password or key, token, and matching ports. Verify the receiver SSH host fingerprint before trusting it. Desktop senders still use manual setup; QR import in this working change is Android-only.

## Update and troubleshooting

Open About → Check for updates, stop/disconnect and disarm the receiver if prompted, then fully Quit and reopen. If an older checkout lacks the updater, use `git pull --ff-only` from this role branch and rerun its installer. Public read access does not need GitHub authentication. Do not discard local edits or configuration to force an update.

- **Connection refused:** check the receiver IP, SSH service, firewall, TCP forwarding, receiver app, and matching ports.
- **No typing:** confirm the receiver is armed, the intended editor is focused, and required OS input permissions are granted.
- **Unexpected stop after a focus change:** inspect the destination, refocus the intended editor, and explicitly start a new send. Uncertain keystrokes are never replayed automatically.
- **No update dot:** confirm network access and the original role checkout; a dot appears only for a newer compatible published release.
- **Hidden window:** use the tray/menu-bar Show action or reopen the installed launcher.

See [README](README.md), [test evidence](TEST_REPORT.md), and [releases](https://github.com/indipranisha/GhostKeys/releases). Packaged Linux update, signed macOS/Windows installers, and physical Bluetooth validation remain release gates.

## Humanised batching

Linux sender now has a **Batch** tab beside Humanise, with **Character / Batch** mode and a **2–64 character** size. In Batch mode, the Mac applies saved Humanise values; those fields are read-only until Character is selected. Update/restart both endpoints and reconnect. See [Humanised batch usage and controls](HUMANISED_BATCH.md).

## Humanised batch upgrade

Update the role-specific sender and receiver from their respective branches and restart/reconnect both. Choose Batch in typing preferences, then set 2–64 characters. Configure Humanise in Character mode before switching to Batch; the values remain active. See [protocol and usage](BATCH_PROTOCOL.md) and [iOS hardware status](IOS_HARDWARE_TESTING.md).

## Repair an update blocked by a dirty checkout

Quit GhostKeys, then run this one-command bootstrap. It creates a fresh official source checkout and keeps your old checkout, app settings and stored credentials. The installer may request your normal Debian administrator permission.

```sh
task_setup=$(mktemp) && curl -fsSL "https://raw.githubusercontent.com/indipranisha/GhostKeys/sender-linux/Install%20GhostKeys%20Sender.sh" -o "$task_setup" && bash "$task_setup"
```

Future About → Update operations use the isolated snapshot updater. No GitHub token is required.
