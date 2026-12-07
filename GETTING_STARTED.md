# Install GhostKeys on your devices

Install a Sender where you compose text and a Receiver where you want it typed. Select the platform and role below for the detailed prerequisites, setup steps, permissions and upgrade instructions.

[GhostKeys 2.4.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.4.0) · [SHA256SUMS.txt](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/SHA256SUMS.txt)

| Platform | Sender guide and downloads | Receiver guide and downloads |
|---|---|---|
| Linux | [Sender guide](https://github.com/indipranisha/GhostKeys/blob/sender-linux/HOW_TO_INSTALL.md)<br>[Setup ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-sender-linux-setup.zip) | [Receiver guide](https://github.com/indipranisha/GhostKeys/blob/receiver-linux/HOW_TO_INSTALL.md)<br>[Setup ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-receiver-linux-setup.zip) |
| macOS | [Sender guide](https://github.com/indipranisha/GhostKeys/blob/sender-macos/HOW_TO_INSTALL.md)<br>[Setup ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-sender-macos-setup.zip)<br>[Online PKG](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-sender-macos-online-setup.pkg) | [Receiver guide](https://github.com/indipranisha/GhostKeys/blob/receiver-macos/HOW_TO_INSTALL.md)<br>[Setup ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-receiver-macos-setup.zip)<br>[Online PKG](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-receiver-macos-online-setup.pkg) |
| Windows | [Sender guide](https://github.com/indipranisha/GhostKeys/blob/sender-windows/HOW_TO_INSTALL.md)<br>[Setup ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-sender-windows-setup.zip) | [Receiver guide](https://github.com/indipranisha/GhostKeys/blob/receiver-windows/HOW_TO_INSTALL.md)<br>[Setup ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-receiver-windows-setup.zip) |
| Android | [Sender guide](https://github.com/indipranisha/GhostKeys/blob/sender-android/HOW_TO_INSTALL.md)<br>[Signed APK](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-android.apk)<br>[Source ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-sender-android-source.zip) | [Receiver guide](https://github.com/indipranisha/GhostKeys/blob/receiver-android/HOW_TO_INSTALL.md)<br>[Signed APK](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-android-receiver.apk)<br>[Source ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-receiver-android-source.zip) |
| iOS | [Sender guide](https://github.com/indipranisha/GhostKeys/blob/sender-ios/HOW_TO_INSTALL.md)<br>[Source ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-sender-ios-source.zip)<br>[Simulator ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-sender-ios-arm64-simulator-test.zip)<br>[Registered-device IPA](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-sender-ios-development-signed.ipa) | [Receiver guide](https://github.com/indipranisha/GhostKeys/blob/receiver-ios/HOW_TO_INSTALL.md)<br>[Source ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-receiver-ios-source.zip)<br>[Simulator ZIP](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-receiver-ios-arm64-simulator-test.zip)<br>[Registered-device IPA](https://github.com/indipranisha/GhostKeys/releases/download/v2.4.0/GhostKeys-2.4.0-receiver-ios-development-signed.ipa) |

## First run

- **Linux** · On Debian/Ubuntu, extract the role ZIP and run the included installer from a graphical session. Set up OpenSSH for the Receiver and use an X11 desktop for input.
- **macOS** · Run the online PKG or extract the ZIP and launch the included setup command. For the Receiver, enable Remote Login for the intended account and grant its runtime Accessibility access.
- **Windows** · On Windows 10 or 11, extract the role ZIP and run its setup command. The Receiver needs Windows OpenSSH Server and an interactive desktop.
- **Android** · On Android 12 or later, open the verified role APK and allow installation from that source if prompted. For the Receiver, enable and select the GhostKeys input method and start its built-in SSH service.
- **iOS** · On iOS 16 or later, build the role from source with your Apple signing team and install through Xcode. The published development IPA is for the registered test device and has a profile expiry. The Apple Silicon simulator ZIP works in Simulator. For the Receiver, configure the trusted relay and select the GhostKeys keyboard with Full Access.

Follow the [iOS relay setup](https://github.com/indipranisha/GhostKeys/blob/receiver-ios/TRANSPORT_SETUP.md) when receiving on iOS.

## Check the download

Compare the SHA-256 of the downloaded package with the matching entry in SHA256SUMS.txt. On Linux use `sha256sum`, on macOS use `shasum -a 256`, and on Windows use PowerShell’s `Get-FileHash -Algorithm SHA256`.

Desktop packages are online/source installers and require Internet access for dependencies. The published iOS development packages require Apple signing; use the source route with your own signing team for another physical device.

## Send a test

Follow the [usage guide for this branch](HOW_TO_USE.md) to connect and verify the SSH host fingerprint, arm the Receiver, and send sample text into a supported focused field. Keep credentials and receiver tokens private.
