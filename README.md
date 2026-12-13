# GhostKeys Receiver CLI

**Sent text remotely. Effortlessly!**

Python-based, terminal-first receiver for Windows, macOS and Linux. This branch contains only the CLI receiver and its required modules; no Tk GUI, tray app, Android/iOS project or embedded SSH server. It uses the existing compatible GhostKeys protocol and native input backends. Version **2.6.0** adds these CLI applications to the coordinated GhostKeys release. Platform limitations and validation scope are documented; this is not an all-platform hardware certification.

[CLI Sender](https://github.com/indipranisha/GhostKeys/tree/cli-sender) · [CLI Receiver](https://github.com/indipranisha/GhostKeys/tree/cli-receiver) · [Documentation index](DOCUMENTATION.md) · [Project website](https://ghostkeys.prateekdubey.in/)

```sh
python -m pip install "git+https://github.com/indipranisha/GhostKeys.git@cli-receiver"
```

Requires Python 3.11+ and Git. For isolated source installation, run `python3.13 install.py` (`py -3.13 install.py` on Windows). Read [OS prerequisites and permissions](HOW_TO_INSTALL.md), especially Linux X11/xdotool and macOS Accessibility. Dependencies are selected per platform; no GUI toolkit is required.

## Receiver quick start

```sh
ghostkeys-receiver doctor
ghostkeys-receiver configure receiver_port=8765 username=YOUR_OS_SSH_USER
ghostkeys-receiver run
```

Inside its console use `token copy` or `pairing --ip YOUR_LAN_IPV4 --qr` privately, then `arm` when ready. Keep the target field open/focused; the Sender countdown gives you time to switch. The OS SSH server is a separate prerequisite. For an unattended console use `run --headless`; it still requires the Receiver's interactive desktop. Configure the Sender to request arming explicitly.

## Functionality

- SSH host verification, password/key/agent auth and token-authenticated loopback protocol; separate application heartbeat.
- Local/remote Arm/Disarm, disconnect, persistent arming, focus checks, Escape safety and cooperative Stop.
- Character or receiver-paced Batch (2–128, default 16), up to 800 configured WPM, millisecond countdown, fixed/random pauses and corrected ASCII mistakes.
- Sender editor: file/stdin/clipboard, Cut/Copy/Paste/Select all, Undo/Redo/Clear, selection, counts and acknowledged progress. Pause/Resume retains the active position.
- Named profiles, protected optional Sender secrets, private Receiver tokens, rotation and terminal/PNG QR export; JSON and optional QR-image import.
- Connection/peer details, acknowledged transfer rates in B/s, char/s, words/s, char/min and words/min; coded diagnostics and offline command help.
- Guarded updates from the correct public CLI branch; best-effort background update check in interactive sessions with no offline analytics errors. No telemetry collection.

Some capabilities above apply to the other CLI role; see [the command reference](COMMANDS.md) for exactly which commands this role exposes.

## Platform limits and validation

A Sender works in a terminal on all three OSes. A Receiver needs an interactive input session: macOS Accessibility, Windows compatible privilege/desktop, or **Linux X11**. Wayland Receiver, secure login/UEFI surfaces and Bluetooth/USB HID are not supported. Do not interpret a configuration ceiling or CI pass as a guarantee of actual throughput or every target application.

[Tested results](TEST_REPORT.md) distinguish local native Mac typing, real SSH with a recording backend, cross-platform CI and remaining native/hardware gaps. [Known issues](KNOWN_ISSUES.md) retain these restrictions explicitly. The GUI applications retain their existing functionality. Website deployment and local application installation are separate operations.

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in). Apache-2.0; see LICENSE and NOTICE.

[2.6.0 downloads and checksums](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0) · [2.6.0 changes](RELEASE_2.6.0.md)
