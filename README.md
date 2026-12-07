<p align="center"><img src="ghostkeys-logo.svg" width="96" height="96" alt="GhostKeys logo"></p>

**[Download and install GhostKeys](DOWNLOADS.md)**

# GhostKeys — macOS Sender

**Version 2.3.1.** This branch contains only the sender-macos installation role.

GhostKeys sends pasted text over an authenticated SSH tunnel to a GhostKeys receiver. It preserves spaces and line breaks, offers 1–800 WPM pacing, countdown, fixed or random character pauses, optional corrected typing mistakes, live text highlighting, and acknowledged transfer counts. The Network and Receiver ovals control connection and arming. The receiver must be running and accessible through an SSH server; this sender does not create a USB or Bluetooth keyboard.

## Install on a Mac

Install Git and Python 3.11+ with Tk, then run:

```sh
git clone --branch sender-macos https://github.com/indipranisha/GhostKeys.git GhostKeys-macOS-Sender
cd GhostKeys-macOS-Sender
./install.sh
```

The installer can install Homebrew Python/Tk when Homebrew is already available. It creates a separate sender environment at `~/.local/share/ghostkeys-sender` and a **GhostKeys Sender** launcher in Applications and on the Desktop. It does not replace an installed Mac receiver. Open the launcher by double-clicking it. No macOS Accessibility permission is needed on the sender; the receiver needs its platform's text-input permission.

## Connect and send

1. On the receiver, start GhostKeys and enable the SSH service for its machine. Note its IPv4 address, SSH username, token and receiver port.
2. Open sender Settings. Enter the receiver IPv4 address, SSH port, username, password or private-key path, token, local port and receiver port. Password and token are saved in the macOS Keychain only when **Remember** is selected. Check the SSH host fingerprint before accepting it.
3. Click the Network oval to connect, then the Receiver oval to arm. Focus an ordinary text editor on the receiver. Paste text in the sender, set timing and Humanise preferences, and Start.
4. Pause/Resume retains the current text position. Stop ends the session. Click the ovals again to disarm or disconnect.

The receiver remains armed until manually disarmed or quit. Disconnecting does not guarantee that uncertain keystrokes were delivered; inspect the last acknowledged highlight before restarting. A receiver must be in an unlocked graphical session. Firmware, UEFI, secure login screens and sleeping receivers are outside the SSH receiver's reach.

## Updates and limitations

About displays the repository and checks for newer stable tags for the `sender-macos` role. A local candidate is not replaced by an older published version. Update checks require Internet access, Git and the original checkout. Automatic checks do not change files. Once a newer role release is published, stop playback, disconnect, use About → Check for updates, then fully quit and reopen the app. No GitHub token is needed for public read access.

SSH must reach the receiver computer; phone hotspots may isolate clients. If forwarding fails, check that the GhostKeys receiver is running, the port matches and the SSH server permits TCP forwarding. If a connected receiver quits, GhostKeys detects the lost heartbeat and clears the state. At high WPM, round-trip time and receiver input processing can lower the actual rate.

See [INSTALLATION.md](INSTALLATION.md) for setup and troubleshooting, [TEST_REPORT.md](TEST_REPORT.md) for verification scope, and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for asset and dependency licenses. The project is open source under [Apache 2.0](LICENSE); preserve the developer attribution in [NOTICE](NOTICE). Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).

## Documentation

[All guides](DOCUMENTATION.md) · [Install](HOW_TO_INSTALL.md) · [Use](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md)

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).

[Installed Sender/Receiver application names](APP_NAMING.md).

## Humanised batching across platforms

Character/Batch mode, 2–64 character jobs, receiver-side timing and retained read-only Humanise settings are described in [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). Update both endpoints to negotiate `humanised_batch_v2`; older Character connections remain supported. [iOS Sender and Receiver remain hardware untested](IOS_HARDWARE_TESTING.md).

Build evidence and limitations: [BATCH_BUILD_REPORT.md](BATCH_BUILD_REPORT.md).

[Release 2.3.1: installation, changes and validation limits](RELEASE_2.3.1.md).

[Patch 2.3.1: fixes, installation and validation scope](RELEASE_2.3.1.md).
