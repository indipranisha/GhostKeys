# GhostKeys build and instruction directory

Documentation updated 10 December 2026. Choose one Sender and the Receiver for the destination OS. The repository is public and Apache-2.0 licensed; public installation does not require a GitHub token. Download roles separately; do not combine their application directories.

[Published 2.4.0 downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.4.0) · [Project website](https://ghostkeys.prateekdubey.in) · [GitHub Wiki](https://github.com/indipranisha/GhostKeys/wiki)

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

## Publication boundary

This is a documentation-only branch update. Published app version remains 2.4.0. The published batch range is 2–64, default 16. Candidate changes—including the 128-character maximum, named connection profiles, expanded Help/shortcuts, labeled preference switches, optional app metrics and further UI/installer fixes—remain unpublished pending cross-platform acceptance. A guide describing those candidates does not make them downloadable from the stable release. Locally renewed development IPAs are separate test artifacts; downloading a published IPA does not renew its Apple profile.

Every role's INSTRUCTIONS.md covers installation, permissions, first connection, operation, updates, troubleshooting, limitations and an acceptance checklist. Publishing these instructions does not publish an application release or establish uncompleted native/physical tests.
