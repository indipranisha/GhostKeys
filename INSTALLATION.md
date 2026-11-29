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

Double-click **SSH HID Keyboard Sender** on the Desktop. The application-menu entry also works. If your desktop asks, choose **Allow Launching** once for the Desktop shortcut. The installer attempts to mark it trusted; some desktop policies require that one graphical confirmation.

If an old launcher is missing, pull this branch and rerun the installer once. Everyday application use and future About updates do not require an open terminal.

## Update

Use **About → Check for updates**, then quit and reopen. The first upgrade from an older installation without Update requires `git pull --ff-only` followed by this branch's installer. Upgrade both endpoints to 0.15.0 before using sender Arm/Disarm. The sender rejects an older receiver that lacks remote controls.

## Configuration and troubleshooting

Settings live under `~/.config/ssh-hid-keyboard` (Windows: `%APPDATA%/ssh-hid-keyboard`). Receiver token: `receiver-token`; receiver ports: `receiver-settings.json`; sender preferences: `sender.json`; remembered secrets: OS credential store. Keep tokens private. Deleting the receiver token while it is quit rotates it on next launch; update sender Settings afterward.

Receiver Port is the application listener (default 8765); Local Port is the sender's forwarding socket; SSH Port is the OS SSH service (default 22). The sender manages its SSH tunnel; close an old manual tunnel if it occupies Local Port. “Connection refused” means check the SSH service/listener and matching ports. A changed SSH host key is rejected and must be investigated manually.

Receiver arming persists until explicit Disarm or Quit. An already-active-session error is distinct from Disarmed: stop or disconnect the sender before starting another session. No uncertain key acknowledgement is retried automatically; inspect the destination after a connection/input error.

For BCM4360 Wi-Fi, setup checks the `wl` driver and NetworkManager. If packages are installed but `bcma-pci-bridge` remains active, reboot and run `./setup.sh --check`. Debian places dkms under `/usr/sbin`; use `sudo dkms status`. The setup script enables the appropriate non-free package source when broadcom-sta-dkms has no candidate. Driver discovery cannot download packages without a working temporary network connection.

A graphical Secret Service keyring must be unlocked to remember credentials. If unavailable, uncheck Remember for a session-only connection; credentials are never silently saved as plaintext.
