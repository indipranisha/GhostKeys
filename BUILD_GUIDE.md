# GhostKeys build and instruction directory

Documentation updated 11 December 2026. Choose one Sender and the Receiver for the destination OS. The repository is public and Apache-2.0 licensed; public installation does not require a GitHub token. Download roles separately; do not combine their application directories.

[Published 2.6.0 downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0) · [Project website](https://ghostkeys.prateekdubey.in) · [GitHub Wiki](https://github.com/indipranisha/GhostKeys/wiki)

| OS | Sender instructions | Receiver instructions |
|---|---|---|
| Linux | [sender-linux](https://github.com/indipranisha/GhostKeys/blob/sender-linux/INSTRUCTIONS.md) | [receiver-linux](https://github.com/indipranisha/GhostKeys/blob/receiver-linux/INSTRUCTIONS.md) |
| macOS | [sender-macos](https://github.com/indipranisha/GhostKeys/blob/sender-macos/INSTRUCTIONS.md) | [receiver-macos](https://github.com/indipranisha/GhostKeys/blob/receiver-macos/INSTRUCTIONS.md) |
| Windows | [sender-windows](https://github.com/indipranisha/GhostKeys/blob/sender-windows/INSTRUCTIONS.md) | [receiver-windows](https://github.com/indipranisha/GhostKeys/blob/receiver-windows/INSTRUCTIONS.md) |
| Android | [sender-android](https://github.com/indipranisha/GhostKeys/blob/sender-android/INSTRUCTIONS.md) | [receiver-android](https://github.com/indipranisha/GhostKeys/blob/receiver-android/INSTRUCTIONS.md) |
| iOS | [sender-ios](https://github.com/indipranisha/GhostKeys/blob/sender-ios/INSTRUCTIONS.md) | [receiver-ios](https://github.com/indipranisha/GhostKeys/blob/receiver-ios/INSTRUCTIONS.md) |

## Choose the connection

| Destination | SSH service/account | Keyboard input |
|---|---|---|
| macOS | Remote Login / Mac account | Receiver with Accessibility approval |
| Linux | OpenSSH / Linux account | Receiver in supported X11 desktop |
| Windows | Windows OpenSSH / Windows account | Receiver in interactive desktop |
| Android | Receiver's built-in SSH / app-created account | Selected GhostKeys Keyboard in target field |
| iOS | SSH on your trusted Mac/Linux relay / relay host account | Selected iOS keyboard extension over trusted HTTPS |

Android Sender can additionally use supported Bluetooth HID hardware. The destination then pairs with the phone as a keyboard; a GhostKeys Receiver application is not required for that mode. Other Sender builds use Network mode. No laptop-to-laptop USB HID mode is provided.

## Release status

Version **2.6.0** includes the shipped 2.5.0 controls (batch 2–128/default 16, named profiles, Help/shortcuts and optional metrics) plus the approved 4 px role icons and grey shared branding. See [release notes](RELEASE_2.6.0.md) and attached CI/package records for exact validation and platform limitations. Development-signed iOS builds retain finite profile expiries.

## Command-line applications

The two additional CLI branches work on Windows, macOS and Linux with Python 3.11+: [CLI Sender](https://github.com/indipranisha/GhostKeys/tree/cli-sender) and [CLI Receiver](https://github.com/indipranisha/GhostKeys/tree/cli-receiver). Follow each branch's HOW_TO_INSTALL.md for isolated installation and OS permissions. Their private settings are separate from GUI settings. Linux CLI Receiver requires X11; no mobile CLI build is provided.
