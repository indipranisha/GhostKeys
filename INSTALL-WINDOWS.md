# Install SSH HID Keyboard 0.8 on Windows

This guide installs the **sender** on Windows 10 (22H2) or Windows 11. A Mac runs the receiver. Both computers must be on a network where Windows can reach the Mac. A direct USB cable between laptops does not make either one a USB keyboard.

1. Connect Windows to the internet. Install [Git for Windows](https://git-scm.com/download/win) and [GitHub CLI](https://cli.github.com/) if missing. Open PowerShell and run `gh auth login`. Sign in to the GitHub account that can access this private repository.
2. Open PowerShell **as Administrator**. Clone this branch and enter the folder:

   ```powershell
   gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard -- --branch windows --depth 1
   cd ssh-hid-keyboard
   ```

3. Install the sender and its dependencies:

   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass -Force
   .\install.ps1
   ```

   The setup checks adapters, routing and DNS; installs the OpenSSH Client Windows capability and Python/Tk if needed; and reports any device lacking a driver. If Python was newly installed but validation cannot see it, close PowerShell, open it as Administrator again, then rerun the two commands above. If a network driver is missing, install a signed driver via Windows Update → Advanced options → Optional updates, restart, and rerun.
4. Validate the prerequisites and start the sender:

   ```powershell
   .\setup.ps1 -Mode Check
   & "$env:LOCALAPPDATA\Programs\SSH HID Keyboard\bin\ssh-hid-keyboard.cmd"
   ```

   A new terminal can also run `ssh-hid-keyboard` after the installer adds its folder to your user PATH.
5. On the Mac, clone this same private branch or copy the project folder. Install Python 3.10+ with Tk, then run the receiver setup in Terminal from the project folder:

   ```sh
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements-mac.txt
   .venv/bin/python mac_receiver.py
   ```

   Grant Accessibility access to the Python/Terminal process in System Settings → Privacy & Security → Accessibility, then restart the receiver. Enable Remote Login in System Settings → General → Sharing for the Mac account you will use. Note the Mac's LAN address and account short name.
6. In a separate Windows PowerShell window, open the encrypted tunnel and leave that window running:

   ```powershell
   ssh -N -T -o ExitOnForwardFailure=yes -o ServerAliveInterval=10 -o ServerAliveCountMax=2 -L 127.0.0.1:8765:127.0.0.1:8765 YOUR_MAC_USER@YOUR_MAC_LAN_ADDRESS
   ```

   Replace both uppercase placeholders. Verify the Mac's SSH host key when first prompted.
7. In the Mac receiver, click **Arm for 10 minutes** and copy its session token to the Windows sender. Paste a short test into the sender, click **Start**, and focus a blank plain-text document on the Mac during the countdown. Use **STOP / Disarm** on the Mac or **STOP** on Windows to stop.

The receiver must be running and armed for each session. See [README.md](README.md) for timing, whitespace handling and safety limits. The Windows installation and Mac Accessibility step have not been tested together on the user's two computers.
