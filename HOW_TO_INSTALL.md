# Install GhostKeys Receiver on Linux

**Historical hardware evidence: iOS Sender and Receiver 2.5.1 passed the documented exact-text workflows on 11 December 2026. The 2.6.0 release preserves that logic; no fresh physical-device pass is implied.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

**Complete guide:** [installation, permissions, connection, usage and troubleshooting](INSTRUCTIONS.md) · [all ten builds](BUILD_GUIDE.md).

Version **2.6.0** · branch `receiver-linux` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0)

## Requirements

Debian/Ubuntu with a graphical desktop, Internet access, Git, Python 3.11+ with Tk/venv, and a normal user allowed to install system packages. Use an established Ethernet/Wi-Fi/tethering connection before running setup. Package and Wi-Fi driver availability depends on distribution/hardware; this installer is not a universal OS/network-driver image.

## Click installation

Download the matching `receiver-linux` setup ZIP from the [2.6.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0), verify SHA256SUMS.txt, extract it and run **Install GhostKeys Receiver.sh**. Permit “Run as program”/Allow Launching if your file manager asks. It creates a fresh public Git source cache and installs dependencies; package installation may request sudo.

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

## Controls, profiles and offline help

[Candidate controls and connection profiles](CONTROLS_AND_PROFILES.md) · [Help knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Keyboard shortcuts](SHORTCUTS.md) · [Metrics and privacy](googleanaytics.md).

These controls are included in 2.6.0. Use this role’s download and installation instructions; review platform-specific permissions and verification limits before typing.

## Version 2.6.0 changes

Version 2.6.0 includes the fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). [Historical candidate evidence](CROSS_PLATFORM_VALIDATION.md) retains its original dates and scope; consult the 2.6.0 release records for final CI, signing and package verification. Physical-platform limits are explicit in the release notes.

### Installing version 2.6.0

Download the role-specific setup from [Downloads](DOWNLOADS.md), verify SHA256SUMS.txt, then use the click installer or documented terminal installation above. Desktop packages install their online dependencies; macOS setup PKGs are unsigned online bootstrap packages. Preserve the extracted source folder when required for future updates. `prepare_candidate.py` remains an optional developer snapshot tool, not the stable installer.
