# SSH HID Keyboard — Linux sender

Version 0.8. This branch contains only the Linux sender. On a different machine, install one receiver branch: [Windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-windows), [macOS](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-macos), or [Linux X11](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-linux).

1. On Debian/Ubuntu with a graphical desktop, establish internet access. Install Git and GitHub CLI: `sudo apt update && sudo apt install -y git gh`.
2. Run `gh auth login` with an account that can read this private repository.
3. Clone this branch: `gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard-sender -- --branch sender-linux --depth 1`.
4. Run `cd ssh-hid-keyboard-sender && ./install.sh`. It installs Python, Tk, SSH and network packages, then places the launcher at `~/.local/bin/ssh-hid-keyboard`. A temporary connection is needed if the internal network driver is missing.
   If you previously saw `broadcom-sta-dkms has no installation candidate`, run `git pull --ff-only` in this folder and rerun `./install.sh`. The setup now enables Debian's `non-free` package component when that driver has no candidate.
5. Run `./setup.sh --check`, then start `~/.local/bin/ssh-hid-keyboard`.
   On a BCM4360 machine, `./setup.sh --check` also verifies that the Wi-Fi card is using `wl` and appears in NetworkManager. If packages are installed but it still uses `bcma-pci-bridge`, reboot with the temporary network connection attached and check again. Debian places `dkms` in `/usr/sbin`; use `sudo dkms status` if plain `dkms status` says command not found.
6. On the receiver machine, start its SSH server and its receiver app. Follow that branch's README to arm it and obtain its token.
7. On Linux, open a second terminal and leave this SSH tunnel running:

   ```sh
   ssh -N -T -o ExitOnForwardFailure=yes -o ServerAliveInterval=10 -o ServerAliveCountMax=2 -L 127.0.0.1:8765:127.0.0.1:8765 RECEIVER_USER@RECEIVER_LAN_ADDRESS
   ```

8. Enter the receiver token in the sender, paste text, click Start, and focus a safe text field on the receiver during the countdown. Stop from either machine if needed.

The sender uses the same protocol with all three receivers. It preserves spaces and line breaks as keyboard events. The receiving application's editing behavior can still affect the result. The USB connector does not make the sender a physical HID keyboard.

## Version 0.9.0
Timing fields use milliseconds; speed supports 400 WPM. Pause / Resume retains the active session and next character. Choose random character pauses or a fixed N interval. Settings → save configuration stores the token and timing locally in ~/.config/ssh-hid-keyboard/sender.json. Protect this file as a credential. Connection information appears after authentication. SSH tunnel setup remains manual in this release.

## Version 0.9.0
Timing fields use milliseconds; speed supports 400 WPM. Pause / Resume retains the active session and next character. Choose random character pauses or a fixed N interval. Settings → save configuration stores the token and timing locally in ~/.config/ssh-hid-keyboard/sender.json. Protect this file as a credential. Connection information appears after authentication. SSH tunnel setup remains manual in this release.
