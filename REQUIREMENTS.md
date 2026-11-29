# SSH HID Keyboard requirements

## Linux sender

- A 64-bit Debian 13 or Ubuntu-family desktop with Python 3.10 or newer.
- An X11 or Wayland desktop session. LXQt is supported.
- One working LAN path to the Mac: Wi-Fi, Ethernet, USB Ethernet, or temporary USB phone tethering.
- The packages in `requirements-linux.txt`.
- Enough privileges to install packages with `sudo`.
- GitHub CLI authenticated to an account that can read this private repository when using the one-command installer.

`setup.sh` inventories PCI and USB network devices, reports their current kernel drivers, installs the common firmware/driver package selected from the detected vendor, unblocks radios, starts NetworkManager, and validates Python, Tk, SSH, interfaces, routing, DNS and HTTPS. Driver download cannot happen with no working network path. On a MacBook Air 2017 with a Broadcom BCM4360 adapter, use temporary USB tethering or a USB/Thunderbolt Ethernet adapter for the first run; the setup then installs `broadcom-sta-dkms` and the matching kernel headers.

## Mac receiver

- macOS with Python 3.10 or newer and Tk.
- The Python packages in `requirements-mac.txt`.
- Accessibility permission for the Python/terminal process running the receiver.
- Remote Login enabled for the chosen macOS account.
- The Mac and Linux sender reachable on the same LAN.

## USB limitation

SSH HID Keyboard sends keystrokes through an encrypted SSH tunnel over the LAN. It does not turn an ordinary laptop USB host port into a USB HID device. Physical USB HID mode requires hardware with a USB device controller and a port wired for device/peripheral mode.

