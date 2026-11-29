# SSH HID Keyboard — macOS receiver

This branch contains only the macOS receiver. Install [sender-linux](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-linux) or [sender-windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-windows) on another machine.

1. Install Git and [GitHub CLI](https://cli.github.com/), then run `gh auth login` with access to this private repository. Install [Python 3.10+ with Tk](https://www.python.org/downloads/macos/) or Homebrew.
2. In Mac Terminal, clone this branch and run its installer:

   ```sh
   gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard-receiver -- --branch receiver-macos --depth 1
   cd ssh-hid-keyboard-receiver
   ./install.sh
   ~/.local/bin/ssh-hid-keyboard
   ```

3. In System Settings → Privacy & Security → Accessibility, permit the Python or Terminal application running the receiver. Restart the receiver after granting access. In System Settings → General → Sharing, enable Remote Login for your Mac account.
4. Note your Mac account short name and LAN address. On the sender machine, open the SSH tunnel shown in its branch README, using this account and address.
5. In the receiver, click **Arm receiver** and copy its token into the sender. Focus a safe plain-text field on the Mac during the sender countdown. Changing applications during a session disarms the receiver. **STOP / Disarm** and Escape on the Mac stop typing.

The receiver listens only on `127.0.0.1:8765`; SSH provides the encrypted connection. The token is regenerated every launch. Arming has no timer; it ends when you stop, close the app, press Escape, change the focused application during a session, or complete a send. Keep the receiver visible during typing. macOS Accessibility permission is required; secure input fields and some apps reject synthetic events. Spaces and Returns are emitted as keyboard events. This is not a physical USB HID device.
