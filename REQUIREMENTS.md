# SSH HID Keyboard requirements

## Sender: Windows or Linux

The sender GUI is cross-platform. Windows and Linux use the same Python/Tk application and SSH tunnel protocol.

### Linux

- A 64-bit Debian 13 or Ubuntu-family desktop with Python 3.10 or newer.
- An X11 or Wayland desktop session. LXQt is supported.
- One working LAN path to the Mac: Wi-Fi, Ethernet, USB Ethernet, or temporary USB phone tethering.
- The packages in `requirements-linux.txt`.
- Enough privileges to install packages with `sudo`.
- GitHub CLI authenticated to an account that can read this private repository when using the one-command installer.

`setup.sh` inventories PCI and USB network devices, reports their current kernel drivers, installs the common firmware/driver package selected from the detected vendor, unblocks radios, starts NetworkManager, and validates Python, Tk, SSH, interfaces, routing, DNS and HTTPS. Driver download cannot happen with no working network path. On a MacBook Air 2017 with a Broadcom BCM4360 adapter, use temporary USB tethering or a USB/Thunderbolt Ethernet adapter for the first run; the setup then installs `broadcom-sta-dkms` and the matching kernel headers.

### Windows

- 64-bit Windows 10 version 22H2 or Windows 11 with PowerShell 5.1 or newer.
- The items in `requirements-windows.txt`.
- Administrator access for Windows capabilities and device rescan.
- WinGet if Python must be installed automatically.

`setup.ps1` inventories Plug and Play network devices and adapters, rescans hardware through Windows PnP, installs the Microsoft OpenSSH Client capability, installs Python with Tk through WinGet when needed, and validates drivers, routing, DNS and HTTPS. Windows remains responsible for matching signed drivers to hardware. If a network device has no working driver, the setup reports its exact Plug and Play identity and directs the user to Windows Update's optional driver updates rather than downloading an unverified vendor package.

## Mac receiver

- macOS with Python 3.10 or newer and Tk.
- The Python packages in `requirements-mac.txt`.
- Accessibility permission for the Python/terminal process running the receiver.
- Remote Login enabled for the chosen macOS account.
- The Mac and Linux sender reachable on the same LAN.

## USB limitation

SSH HID Keyboard sends keystrokes through an encrypted SSH tunnel over the LAN from either Windows or Linux. It does not turn an ordinary laptop USB host port into a USB HID device. Physical USB HID mode requires hardware with a USB device controller and a port wired for device/peripheral mode.

