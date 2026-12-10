# Install GhostKeys Receiver on Linux

For the current role-specific walkthrough, use [the complete instructions](INSTRUCTIONS.md), including [troubleshooting](INSTRUCTIONS.md#connection-checks-and-troubleshooting), [platform limits](INSTRUCTIONS.md#limits-and-safe-use) and [unpublished candidate differences](INSTRUCTIONS.md#unpublished-candidate-differences).

Version **2.4.0** · branch `receiver-linux` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.4.0)

## Requirements

Debian/Ubuntu with a graphical desktop, Internet access, Git, Python 3.11+ with Tk/venv, and a normal user allowed to install system packages. Use an established Ethernet/Wi-Fi/tethering connection before running setup. Package and Wi-Fi driver availability depends on distribution/hardware; this installer is not a universal OS/network-driver image.

## Click installation

Download the matching `receiver-linux` setup ZIP from the [2.4.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.4.0), verify SHA256SUMS.txt, extract it and run **Install GhostKeys Receiver.sh**. Permit “Run as program”/Allow Launching if your file manager asks. It creates a fresh public Git source cache and installs dependencies; package installation may request sudo.

## Terminal installation

```sh
sudo apt update
sudo apt install -y git
git clone --branch receiver-linux --single-branch --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-receiver-linux
cd ghostkeys-receiver-linux
./install.sh
```

Launch **GhostKeys Receiver** from the application menu/Desktop. Keep the source checkout for updates. Run the GUI as your normal logged-in user.

## Permissions and first run

Use an X11/Xorg session; the XTest/xdotool receiver cannot inject arbitrary input under Wayland. Run in the unlocked desktop session. Install/enable OpenSSH (`sudo systemctl enable --now ssh`) and restrict the firewall to trusted LAN SSH. Do not run the GUI as root.

## Upgrade and recovery

Back up settings and verify checksums before installing. In-place official updates preserve application identity and credentials. Do not uninstall to fix ordinary network errors. Public GitHub downloads require no token. Keep SSH/private signing keys outside the repository. If an old desktop updater refuses local edits, run the fresh role click installer once; it uses a new source cache and preserves your edited checkout. See [known issues](KNOWN_ISSUES.md).
