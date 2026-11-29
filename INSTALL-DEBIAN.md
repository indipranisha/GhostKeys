# Install SSH HID Keyboard 0.8 on Debian

This guide installs the **sender** on Debian 13 with a graphical desktop such as LXQt. A Mac runs the receiver. Both computers must be able to reach each other over the network. The app does not use a direct USB HID connection.

1. Finish Debian installation and boot into the desktop. The 64 MB Debian `mini.iso` is only an installer: this project's setup cannot run inside it. During Debian installation, use a working Wi-Fi connection, USB phone tethering, or USB/Thunderbolt Ethernet adapter. If the internal Wi-Fi has no driver, keep the temporary network connection attached after the first boot.
2. Open a Debian terminal and install Git and GitHub CLI:

   ```sh
   sudo apt update
   sudo apt install -y git gh
   gh auth login
   ```

   Sign in to the GitHub account with access to this private repository. The network must already work to download packages and clone the repository.
3. Clone the Linux branch:

   ```sh
   gh repo clone indipranisha/ssh-hid-keyboard ssh-hid-keyboard -- --branch linux --depth 1
   cd ssh-hid-keyboard
   ```

4. Run the installer. It performs network hardware detection, installs Linux dependencies and supported driver packages, validates the system, and creates the sender launcher:

   ```sh
   ./install.sh
   ```

   If it reports **no working network route**, reconnect the temporary adapter or phone tether and rerun it. If it reports an unsupported network device, use the displayed PCI/USB identity to find the driver from Debian or the hardware vendor. It does not guess or download arbitrary drivers. A MacBook Air 2017 with BCM4360 Wi-Fi normally requires the `broadcom-sta-dkms` package, which the setup selects when it detects that device. A restart may be needed after driver installation.
5. Check the result and launch the sender:

   ```sh
   ./setup.sh --check
   ~/.local/bin/ssh-hid-keyboard
   ```

6. On the Mac, clone this same private branch or copy the project folder. Install Python 3.10+ with Tk, then run the receiver setup in Terminal from the project folder:

   ```sh
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements-mac.txt
   .venv/bin/python mac_receiver.py
   ```

   Grant Accessibility access to the Python/Terminal process in System Settings → Privacy & Security → Accessibility, then restart the receiver. Enable Remote Login in System Settings → General → Sharing for the Mac account you will use. Note the Mac's LAN address and account short name.
7. In a separate Debian terminal, open the encrypted tunnel and leave that terminal running:

   ```sh
   ssh -N -T -o ExitOnForwardFailure=yes -o ServerAliveInterval=10 -o ServerAliveCountMax=2 -L 127.0.0.1:8765:127.0.0.1:8765 YOUR_MAC_USER@YOUR_MAC_LAN_ADDRESS
   ```

   Replace both uppercase placeholders. Verify the Mac's SSH host key when first prompted.
8. In the Mac receiver, click **Arm for 10 minutes** and copy its session token to the Debian sender. Paste a short test into the sender, click **Start**, and focus a blank plain-text document on the Mac during the countdown. Use **STOP / Disarm** on the Mac or **STOP** on Debian to stop.

The receiver must be running and armed for each session. See [README.md](README.md) for timing, whitespace handling and safety limits. The Debian installation and Mac Accessibility step have not been tested together on the user's two computers.
