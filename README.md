# SSH HID Keyboard — Windows sender

Version 0.8. This branch contains only the Windows sender. On a different machine, install one receiver branch: [Windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-windows), [macOS](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-macos), or [Linux X11](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-linux).

1. Connect Windows to the internet. Install [Git for Windows](https://git-scm.com/download/win) and [GitHub CLI](https://cli.github.com/). Run `gh auth login` using an account with access to this private repository.
2. Open PowerShell as Administrator. Clone this branch and enter its folder:

   ```powershell
   gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard-sender -- --branch sender-windows --depth 1
   cd ssh-hid-keyboard-sender
   ```

3. Run `Set-ExecutionPolicy -Scope Process Bypass -Force`, then `.\install.ps1`. The installer checks network devices, installs Python/Tk and OpenSSH if needed, and creates a launcher. If it installs Python but cannot find it in the same terminal, reopen PowerShell as Administrator and rerun `.\install.ps1`.
4. Validate with `.\setup.ps1 -Mode Check`. Open a new PowerShell window and run `ssh-hid-keyboard` (or use the full launcher path printed by the installer).
5. On the receiver machine, start its SSH server and its receiver app. Follow that branch's README to arm it and obtain its token.
6. In a second Windows PowerShell window, leave this SSH tunnel running:

   ```powershell
   ssh -N -T -o ExitOnForwardFailure=yes -o ServerAliveInterval=10 -o ServerAliveCountMax=2 -L 127.0.0.1:8765:127.0.0.1:8765 RECEIVER_USER@RECEIVER_LAN_ADDRESS
   ```

7. Enter the receiver token in the sender, paste text, click Start, and focus a safe text field on the receiver during the countdown. Stop from either machine if needed.

The sender uses the same protocol with all three receivers. It preserves spaces and line breaks as keyboard events. The receiving application's editing behavior can still affect the result. The USB connector does not make the sender a physical HID keyboard.

## Version 0.9.0
Timing fields use milliseconds; speed supports 400 WPM. Pause / Resume retains the active session and next character. Choose random character pauses or a fixed N interval. Settings → save configuration stores the token and timing locally in ~/.config/ssh-hid-keyboard/sender.json. Protect this file as a credential. Connection information appears after authentication. SSH tunnel setup remains manual in this release.
