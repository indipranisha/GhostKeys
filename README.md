# SSH HID Keyboard — Windows receiver

This branch contains only the Windows receiver. Install [sender-linux](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-linux) or [sender-windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-windows) on another machine.

1. Install [Python 3.10+ with Tk](https://www.python.org/downloads/windows/), [Git for Windows](https://git-scm.com/download/win), and [GitHub CLI](https://cli.github.com/). Run `gh auth login` with access to this private repository.
2. Open PowerShell as Administrator. Clone this branch, allow scripts in this process, then install:

   ```powershell
   gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard-receiver -- --branch receiver-windows --depth 1
   cd ssh-hid-keyboard-receiver
   Set-ExecutionPolicy -Scope Process Bypass -Force
   .\install.ps1
   ```

3. The installer enables the Windows OpenSSH Server and creates a launcher. If Windows Defender Firewall does not already allow OpenSSH Server on your private LAN, enable its inbound rule in Windows Security. Use a Windows account permitted to sign in through SSH. Note its username (`whoami`) and the computer's LAN address (`ipconfig`).
4. In a normal PowerShell window on the receiver's interactive desktop, start the app using the full launcher path printed by the installer. Keep it open. Locking the desktop or using a noninteractive session prevents typing into applications.
5. On the sender machine, open the SSH tunnel shown in its branch README using the receiver's username and LAN address.
6. Click **Arm receiver**, copy its token into the sender, and focus a safe plain-text field during the sender countdown. Changing the foreground window during a session disarms the receiver. Use **STOP / Disarm** or hold Escape on Windows to stop.

The receiver binds to `127.0.0.1:8765`, and SSH carries the encrypted connection. Arming has no timer; it ends when you stop, close the app, press Escape, change the foreground window during a session, or complete a send. Spaces and Returns use Windows key events; other characters use Windows Unicode input events. Elevated apps, secure desktops and some games may reject input from a normal receiver process. This is not a physical USB HID device.
