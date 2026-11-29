# SSH HID Keyboard — Linux receiver

This branch contains only the Linux receiver. Install [sender-linux](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-linux) or [sender-windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-windows) on another machine.

1. Install Debian/Ubuntu with an **X11** graphical session and a working network connection. This receiver uses X11's `xdotool`; Wayland sessions are not supported. At the login screen, select an X11 session if necessary.
2. Install Git and GitHub CLI, then authenticate to this private repository: `sudo apt update && sudo apt install -y git gh` followed by `gh auth login`.
3. Clone this branch and install:

   ```sh
   gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard-receiver -- --branch receiver-linux --depth 1
   cd ssh-hid-keyboard-receiver
   ./install.sh
   ```

4. Log in to the desktop as the user who will receive the text. Start the receiver from a terminal **inside that X11 session**: `~/.local/bin/ssh-hid-receiver`. The installer enables the SSH service. Keep the receiver open.
5. Note this computer's LAN address (`hostname -I`) and account name (`whoami`). On the sender machine, open the SSH tunnel shown in its branch README using those values.
6. Click **Arm receiver**, copy the displayed token to the sender, and focus a safe plain-text field on this Linux desktop during the sender countdown. Changing the focused window during a session disarms the receiver. Use **STOP / Disarm** or hold Escape to stop.

The receiver binds to `127.0.0.1:8765`, and SSH carries the encrypted connection. Arming has no timer; it ends when you stop, close the app, press Escape, change the focused window during a session, or complete a send. Spaces use X11 Space key events; line breaks use Return key events. Other characters use `xdotool type`; support depends on the active X11 keyboard layout and target application, so test Unicode in your destination. This is not a physical USB HID device.
