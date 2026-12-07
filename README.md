<p align="center"><img src="ghostkeys-logo.svg" width="96" height="96" alt="GhostKeys logo"></p>

**[Download and install GhostKeys](DOWNLOADS.md)**

# GhostKeys — macOS Receiver

Version **2.3.1** · Public open-source repository · Role branch `receiver-macos`

**GhostKeys - Sent text remotely. Effortlessly!**

This desktop release adds receiver token masking, an on-demand pairing QR, sender-reported details, a destination focus guard and optional idle auto-disarm. QR encodes only IPv4, SSH username and receiver token. Keep the QR private. Existing sender clients remain wire-compatible. The role is distributed as source with a clickable launcher created by the installer; it is not a signed macOS package.

**Updating an existing installation:** Quit the running receiver, update its original `receiver-macos` checkout, and run `./install.sh` there. Reopen the Applications launcher. The updater reads the official role branch without switching your checkout and refuses to replace a newer installation with an older version. Receiver controls use crisp Lucide artwork and display-size status ovals.


This branch contains only this installation role. Other roles: [Linux sender](https://github.com/indipranisha/GhostKeys/tree/sender-linux), [Windows sender](https://github.com/indipranisha/GhostKeys/tree/sender-windows), [Android sender](https://github.com/indipranisha/GhostKeys/tree/sender-android), [macOS receiver](https://github.com/indipranisha/GhostKeys/tree/receiver-macos), [Linux receiver](https://github.com/indipranisha/GhostKeys/tree/receiver-linux), [Windows receiver](https://github.com/indipranisha/GhostKeys/tree/receiver-windows).

## Installation

Install Git and Python 3.11+ with Tk (the installer can use Homebrew when needed). Install as your ordinary desktop user:

```sh
git clone --branch receiver-macos --depth 1 https://github.com/indipranisha/GhostKeys.git ssh-hid-keyboard-receiver
cd ssh-hid-keyboard-receiver
./install.sh
```

Open **GhostKeys Receiver** in Applications or its Desktop shortcut. The installer uses your Applications folder if the system Applications folder is not writable. Keep the checkout and the installed Python environment at their original paths.

See [INSTALLATION.md](INSTALLATION.md) for current installation steps, permissions, and click-to-install availability. Desktop prerequisites include Python 3.11+ with Tk and the role-specific system packages; the installer creates a private virtual environment and installs Python requirements.

## Required permissions and first run

1. Open **System Settings → Privacy & Security → Accessibility**. Enable the executable macOS identifies as generating the keyboard input. With this Python-based launcher it may appear as Python or Terminal rather than only GhostKeys Receiver. Start from the installed launcher, approve the actual running interpreter, then fully Quit/reopen. Replacing/moving Python may require approval again. See [Apple’s Accessibility guide](https://support.apple.com/guide/mac-help/allow-accessibility-apps-to-access-your-mac-mh43185/mac).
2. Open **System Settings → General → Sharing → Remote Login**, enable it and allow only the intended SSH user. Note that user’s macOS account name and the Mac’s LAN IPv4 address. Keep the firewall compatible with the chosen SSH service port and SSH TCP forwarding enabled.
3. Keep the receiver in the unlocked graphical user session. No Full Disk Access or Screen Recording permission is needed for GhostKeys typing. The application’s receiver listener stays on loopback; only SSH should be reachable from the sender.
4. Changing SSH Port in GhostKeys Settings only records the existing service port. It does not reconfigure macOS Remote Login.

## Use

1. Launch the receiver and share its token privately.
2. In sender Settings save the receiver IPv4 address, SSH username/credentials, token and ports. Verify the first SSH host fingerprint against the receiver.
3. Connect, arm locally or remotely, paste text, choose Timing/Humanise and focus the receiver’s destination before the countdown finishes.
4. Pause/Resume retains the next character and remaining delay during a healthy session. Stop ends playback. On the Mac receiver, click the Receiver oval to arm or disarm and the connected Network oval to disconnect the sender. Quit closes the receiver.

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
| Receiver is disarmed / active session already exists | Click the Receiver oval to arm. Stop or disconnect an existing typing session before starting another. Arming persists until you click Receiver: Armed or Quit; disconnected and armed can legitimately appear together. |
| Connection drops during typing | Inspect the destination and last acknowledged highlight before restarting. Uncertain keystrokes are never automatically replayed; reconnecting cannot guarantee an exact resume point after a lost acknowledgement. |
| Tabs or control characters rejected; some characters differ | Replace tabs with explicit spaces. Test the destination font/layout/input method; receivers have OS/layout-dependent Unicode limits. Line breaks normalize to Return and spaces remain individual Space events. |
| 400 WPM selected but typing is slower | WPM is a pacing target. SSH round-trip time, corrected-key delays and destination input processing limit actual throughput. Use a reliable low-latency LAN. |
| Hidden window or missing tray menu | Use the tray/menu-bar **Show GhostKeys** action or reopen the Desktop/Application shortcut. If a usable tray is absent, use the taskbar/Dock fallback. |
| No automatic update dot | Open About to see the check status. The installation must have original checkout metadata and GitHub access. Only newer stable global version tags trigger the dot; offline checks retry without blocking. |
| Update reports wrong role, local edits, divergence or missing checkout | Preserve your changes, restore the correct original branch/path and resolve Git history manually, then retry. Do not delete your configuration/credentials. Rerun the role installer if metadata is absent. |
| App still shows old version after updating | Fully **Quit**, including tray instances, then reopen the installed launcher. Closing a receiver window only minimizes it. |
| Logo splash does not appear | A fresh app process is required. Restore does not replay it. On Linux a compositor/XShape is required; unsupported transparency skips the splash instead of showing a square. |
| “Grant Accessibility permission” / no text appears | Enable the actual installed Python/launcher process in Accessibility, fully Quit/reopen, arm the receiver, then focus an ordinary text editor. Approval for a different Python/Terminal does not authorize this interpreter. |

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
