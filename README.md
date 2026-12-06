# GhostKeys — Android receiver candidate

**[Download and install GhostKeys](DOWNLOADS.md)**

Sent text remotely. Effortlessly!

This branch contains only the Android receiver. Version 2.1.2 has signed installation packages; physical-phone acceptance remains open. It is designed for Android 12 (API 31) and later. An external SSH server on the same phone must forward the sender's tunnel to the receiver's loopback port. The app itself never exposes a listener on a network interface.

## Install for local testing

1. Build with JDK 17 and Android SDK 36: `./gradlew :app:assembleDebug`.
2. Install `app/build/outputs/apk/debug/app-debug.apk` on the phone, or use `adb install -r` while USB debugging is enabled.
3. Open GhostKeys Receiver, tap **Enable keyboard**, enable its input method in Android settings, then tap **Choose keyboard** and select GhostKeys.
4. Install and configure a separate SSH server on the phone. Confirm it accepts connections from the sender over the same trusted network and forwards `127.0.0.1:8765` on the phone through SSH. The Android receiver is bound to loopback only.
5. In the sender, enter the phone's network address, the SSH server's username and port, and the receiver token displayed in GhostKeys Receiver. Keep the token private. Arm the receiver, focus a supported text field, and start sending.

The receiver port can be changed in the app while its keyboard service is stopped. Reselect the GhostKeys keyboard to restart the listener on the saved port. Refreshing the token disconnects the current sender. Arming persists after a sender disconnect and keyboard focus changes; it ends on manual disarm or when Android ends the app process.

## Limits and security

- Android permits this receiver to type through its user-enabled input method into supported focused text fields. It cannot inject keys into firmware, system-wide secure surfaces or text fields that reject third-party keyboards.
- The keyboard must remain selected and the target field focused throughout a send. Focus changes end the active typing session.
- The Android sender's existing protocol is used: bearer token, one active sender, five-second connection lease, per-session key acknowledgement, corrected key support and transfer counters.
- The token is stored in app-private preferences with Android backup disabled. Copying it places it on the system clipboard, where other clipboard-aware software may be able to read it. Do not share screenshots of the token.
- The app contains no SSH server and no SSH password. Configure and secure the separate SSH server according to its own instructions.

## Candidate status

The debug and unsigned release APKs compile locally. An Android 15 emulator test verified token controls, typing, Space, Return and corrected-key behavior through a local forward. API 31 and 36 emulator checks passed. Actual SSH interoperability on a physical phone, broader hardware usability and a physical signed-upgrade acceptance remain unverified. See [TEST_REPORT.md](TEST_REPORT.md). Do not publish this branch as a stable release until the gates in [RELEASE_WORKFLOW.md](RELEASE_WORKFLOW.md) pass.

GhostKeys is licensed under Apache 2.0. Developer: Prateek Dubey. Repository: [indipranisha/GhostKeys](https://github.com/indipranisha/GhostKeys).

## Documentation

[All guides](DOCUMENTATION.md) · [Install](HOW_TO_INSTALL.md) · [Use](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md)

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).

[Install the test APK and configure phone SSH](PHONE_TEST_INSTALL.md).
