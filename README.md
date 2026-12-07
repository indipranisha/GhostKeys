<p align="center"><img src="ghostkeys-logo.svg" width="96" height="96" alt="GhostKeys logo"></p>

**[Download and install GhostKeys](DOWNLOADS.md)**

# GhostKeys — Linux Sender

Version **2.3.1** · Public open-source repository · Role branch `sender-linux`

**GhostKeys - Sent text remotely. Effortlessly!**

This desktop release includes compact Network and Receiver controls, transfer status, Humanise settings and up to 800 WPM. The terminal installer creates a clickable desktop launcher. The source archive is not a signed native package.


This branch contains only this installation role. Other roles: [Linux sender](https://github.com/indipranisha/GhostKeys/tree/sender-linux), [Windows sender](https://github.com/indipranisha/GhostKeys/tree/sender-windows), [Android sender](https://github.com/indipranisha/GhostKeys/tree/sender-android), [macOS receiver](https://github.com/indipranisha/GhostKeys/tree/receiver-macos), [Linux receiver](https://github.com/indipranisha/GhostKeys/tree/receiver-linux), [Windows receiver](https://github.com/indipranisha/GhostKeys/tree/receiver-windows).

## Installation

Use Debian/Ubuntu with a graphical desktop and a user allowed to install packages. Establish internet access first (Ethernet, Wi-Fi or tethering). Install checkout tools, clone the public repository, then run the installer:

```sh
sudo apt update
sudo apt install -y git
git clone --branch sender-linux --depth 1 https://github.com/indipranisha/GhostKeys.git ssh-hid-keyboard-sender
cd ssh-hid-keyboard-sender
./install.sh
```

Double-click **GhostKeys Sender** on the Desktop or application menu. If asked, choose **Allow Launching**. Keep the original checkout for in-app updates.

See [INSTALLATION.md](INSTALLATION.md) for current installation steps, permissions, and click-to-install availability. Desktop prerequisites include Python 3.11+ with Tk and the role-specific system packages; the installer creates a private virtual environment and installs Python requirements.

## Required permissions and first run

- Use your normal graphical login; never launch the sender with sudo. Sudo is needed for system-package/driver installation only. If your account is not authorized, an administrator must grant installation access; GhostKeys cannot supply/reset the root password.
- Unlock the desktop Secret Service keyring to remember SSH credentials/tokens. The installer installs the keyring prerequisites. If unavailable, uncheck **Remember** and enter credentials for the current session.
- Allow outbound connections to the receiver’s SSH Port (usually 22) and HTTPS/Git access for installation/updates. No inbound SSH server or Accessibility/input-injection permission is needed on the sender.
- Check `./setup.sh --check` after installation. Network drivers are hardware/distribution-specific; a temporary working connection is required before downloading them.

## Use

1. Launch the receiver and share its token privately.
2. In sender Settings save the receiver IPv4 address, SSH username/credentials, token and ports. Verify the first SSH host fingerprint against the receiver.
3. Connect, arm locally or remotely, paste text, choose Timing/Humanise and focus the receiver’s destination before the countdown finishes.
4. Pause/Resume retains the next character and remaining delay during a healthy session. Stop ends playback; Disarm explicitly disables input. Use Disconnect/Quit when finished.

Typing supports 1–400 WPM, whole-millisecond countdown/pause bounds, fixed or random 1–N character pauses and independently randomized corrected ASCII-letter mistakes. Both endpoints show live connection/arming tags, IP/port details and intended-text transfer totals. Receiver token Copy/Refresh and configurable ports are in the receiver interface. About contains the logo, developer, repository and update action.

## Automatic updates and launcher

Checks run asynchronously at startup and every six hours through the public GitHub repository. Failed/offline checks retry after a minute. A dot appears on About only when a newer stable version tag for this installation role is confirmed; About displays the check result. Discovery never pulls source or changes installation files. About → Check for updates performs the role’s validated Git update only after stopping/disconnecting (receiver also disarmed), preserves secrets/configuration and refreshes launchers. Fully Quit and reopen afterward.

Fresh processes show only the centered transparent logo at 300px height with its aspect ratio preserved. The last 500ms of the two-second splash smoothly zooms and fades before the main window appears. There is no window border; when transparency is unavailable the animation is skipped. Restoring an existing instance skips startup animation.

## Known issues and resolutions

| Symptom / known limitation | Resolution |
| --- | --- |
| Clone/update returns 401/403 or repository not found | Verify the public repository URL, network access and Git proxy configuration. Authentication is not required for public read access. Never paste a token into an issue/log. |
| Connection refused or SSH forwarding cannot open channel | Check the receiver computer/IP, SSH service and SSH Port. Then start the receiver app, match Receiver Port, and verify sshd permits TCP forwarding. SSH running alone does not mean GhostKeys Receiver is running. |
| Local port already in use | Close an old manual tunnel/duplicate sender or choose a free Local Port. Do not change SSH/Receiver Port to solve a local bind conflict. |
| Token rejected after refresh | Copy the current token privately, update sender Settings and reconnect. Token refresh intentionally disconnects the old session. |
| Receiver is disarmed / active session already exists | Arm explicitly for readiness. Stop/disconnect an existing typing session before starting a new one. Arming persists until Disarm or Quit; disconnected and armed can legitimately appear together. |
| Connection drops during typing | Inspect the destination and last acknowledged highlight before restarting. Uncertain keystrokes are never automatically replayed; reconnecting cannot guarantee an exact resume point after a lost acknowledgement. |
| Tabs or control characters rejected; some characters differ | Replace tabs with explicit spaces. Test the destination font/layout/input method; receivers have OS/layout-dependent Unicode limits. Line breaks normalize to Return and spaces remain individual Space events. |
| 400 WPM selected but typing is slower | WPM is a pacing target. SSH round-trip time, corrected-key delays and destination input processing limit actual throughput. Use a reliable low-latency LAN. |
| Hidden window or missing tray menu | Use the tray/menu-bar **Show GhostKeys** action or reopen the Desktop/Application shortcut. If a usable tray is absent, use the taskbar/Dock fallback. |
| No automatic update dot | Open About to see the check status. The installation must have original checkout metadata and GitHub access. Only newer stable global version tags trigger the dot; offline checks retry without blocking. |
| Update reports wrong role, local edits, divergence or missing checkout | Preserve your changes, restore the correct original branch/path and resolve Git history manually, then retry. Do not delete your configuration/credentials. Rerun the role installer if metadata is absent. |
| App still shows old version after updating | Fully **Quit**, including tray instances, then reopen the installed launcher. Closing a receiver window only minimizes it. |
| Logo splash does not appear | A fresh app process is required. Restore does not replay it. On Linux a compositor/XShape is required; unsupported transparency skips the splash instead of showing a square. |
| `hid is not in sudoers` / install permission denied | Ask the machine administrator to authorize package installation or run the required system setup. Launch the finished app under the normal graphical user. |
| Wi-Fi absent / Broadcom BCM4360 shows bcma rather than wl | Use temporary Ethernet/tethering, run supported setup, ensure Debian non-free repositories and matching kernel headers are available, reboot, then check `lspci -nnk`, `nmcli device status` and `sudo dkms status`. Installed packages alone do not prove the correct driver is active. |
| Remembered credentials fail | Unlock the graphical Secret Service keyring. Use session-only credentials if a secure keyring is unavailable; no plaintext fallback is used. |

A changed SSH host key is intentionally rejected. Verify the receiver’s identity independently before updating its trusted-host entry; do not disable host-key validation. This app sends OS keyboard events through SSH, not physical USB HID. USB-B/USB-C connector shape does not establish device-mode support. Firmware/UEFI, secure login desktops and typing while the receiver is asleep are unsupported.

## Configuration, verification and licensing

Settings retain the legacy `ssh-hid-keyboard` identifiers: `~/.config/ssh-hid-keyboard` on Linux/macOS or `%APPDATA%\ssh-hid-keyboard` on Windows. Remembered sender secrets use the OS credential store. Keep receiver tokens private; the application does not log pasted text or authentication secrets.

See [TEST_REPORT.md](TEST_REPORT.md), [CHANGELOG.md](CHANGELOG.md) and the release’s exact native CI results for tested scope and platform skips. Developer usability checks are not a participant study or an unlimited hardware/soak guarantee. Icons are bundled offline; licenses/sources are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [ICON_SOURCES.json](ICON_SOURCES.json).

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in). Repository: [GhostKeys](https://github.com/indipranisha/GhostKeys). GhostKeys is open source under the [Apache License 2.0](LICENSE). Preserve the developer attribution in [NOTICE](NOTICE) when redistributing it. Third-party components and assets retain their own notices.

## 2.0.0 update-status fix

Once a newer stable release has been confirmed, its About dot stays visible during an offline retry. About reports the check error, and retries continue; a successful check clears the dot when no newer release remains. Public read access does not require Git credentials. Update from your existing role branch, fully Quit the tray instance and reopen the launcher. Configuration paths and OS permissions are unchanged.

## Migration to 2.0.0

Desktop roles require **Python 3.11+ with Tk** for patched Pillow 13. Existing Python 3.11/3.13 installations can use About → Check for updates, then fully Quit/reopen. On Python 3.10, install a supported interpreter first, Quit the app, back up and rename only its `.venv` directory, then rerun the original role installer. Keep the surrounding app directory, source checkout and OS credential store: tokens, protected credentials and settings live outside `.venv`. Installers refuse to overwrite an installation whose existing virtual environment is too old. A 1.3.x updater may report dependency installation failure until this manual interpreter migration is completed; it does not replace the installed application files on that failure. macOS may require Accessibility approval for the new interpreter.

The release pins the audited dependency versions in `requirements-constraints.txt`; installers and updates refresh the dependency graph to those versions. The desktop sender now uses Paramiko 5.1+; the SSH server must support modern signatures such as Ed25519 or RSA-SHA2. Upgrade a legacy RSA/SHA-1-only server. The GhostKeys receiver protocol is unchanged and 1.3.1 peers remain wire-compatible. Android still supports Android 8.0+ (API 26). The signed Android 2.0.0 APK installs over the official 1.3.1 APK without uninstalling.

The stable [2.0.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.0.0) provides the signed Android APK, separate role source archives, checksums and exact CI/security/upgrade evidence. Physical all-device certification and an unlimited soak test are outside the acceptance matrix.

## 2.3.1 local controls candidate

The Network and Receiver status ovals now use matching Lucide plug/unplug artwork and antialiased edges. The receiver also uses icon-only QR/eye controls; sender timing accepts up to 800 WPM. This work remains a local candidate until native role tests and release gates pass.

## Documentation

[All guides](DOCUMENTATION.md) · [Install](HOW_TO_INSTALL.md) · [Use](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md)

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).

[Installed Sender/Receiver application names](APP_NAMING.md).

## Humanised batching

Linux sender now has a **Batch** tab beside Humanise, with **Character / Batch** mode and a **2–64 character** size. In Batch mode, the Mac applies saved Humanise values; those fields are read-only until Character is selected. Update/restart both endpoints and reconnect. See [Humanised batch usage and controls](HUMANISED_BATCH.md).

## Humanised batching across platforms

Character/Batch mode, 2–64 character jobs, receiver-side timing and retained read-only Humanise settings are described in [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). Update both endpoints to negotiate `humanised_batch_v2`; older Character connections remain supported. [iOS Sender and Receiver remain hardware untested](IOS_HARDWARE_TESTING.md).

Build evidence and limitations: [BATCH_BUILD_REPORT.md](BATCH_BUILD_REPORT.md).

[Release 2.3.1: installation, changes and validation limits](RELEASE_2.3.1.md).

[Patch 2.3.1: fixes, installation and validation scope](RELEASE_2.3.1.md).
