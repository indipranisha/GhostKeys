# GhostKeys — Android sender

GhostKeys - Send text over SSH. Watch it type.

Android 8.0 (API 26) or newer. This branch contains only the Android sender. Receiver branches: `receiver-macos`, `receiver-windows`, `receiver-linux`; desktop senders: `sender-linux`, `sender-windows`. The repository remains private.

## Install

Download the signed `GhostKeys-1.3.0-android.apk` from the private GitHub release. Open it on Android and allow installation from your browser/file manager when prompted. No Python, Termux, native SSH package or runtime dependency download is needed. Android itself, network access, the desktop receiver and SSH server are prerequisites. Keep the APK signing identity unchanged for upgrades.

## Connect and type

1. Install and start the appropriate receiver on your computer. Enable its OS input permission and SSH server, and allow SSH TCP forwarding. Put the phone and receiver on a reachable network.
2. Open Settings on Android. Enter the receiver IPv4 address, SSH username/password (or import a private key), receiver token and matching ports. The local forwarding port binds only to `127.0.0.1` on the phone.
3. Connect and verify the SHA256 SSH host fingerprint against the receiver. Changed trusted keys are rejected. Arm the receiver, paste text, choose Timing/Humanise preferences and focus the destination app before the countdown finishes.
4. Start / Resume, Pause and Stop control the send. Pausing preserves the character cursor and remaining delay. Corrections and random pause positions use independent random streams. Tabs/control characters are rejected; spaces and normalized line breaks are sent as individual Space/Return operations.
5. Keep GhostKeys visible. The screen stays awake while sending; backgrounding/locking pauses playback. Return and tap Start / Resume after verifying the connection. Network loss stops uncertain input without automatic replay.

## Updates

Settings accepts an optional fine-grained GitHub token limited to **Contents: read** for `indipranisha/GhostKeys`. It is separate from SSH credentials and never sent to the receiver. Saved secrets/private keys are encrypted with an Android Keystore key; backups are disabled. Uncheck Remember to keep secrets only in memory.

Automatic checks run at startup, on connectivity availability and every six hours while the app process is alive. Offline/unauthorized checks are non-blocking and retry after a minute. About shows the result and an update dot appears only for a newer stable release containing the Android APK. About → Update downloads the release asset, checks GitHub's SHA256 digest, package name/version and the installed signing certificate, then requests Android's installer confirmation. Android may ask you to allow installation from GhostKeys. Updates never pull/execute Kotlin source or silently install APKs.

## Build and verify

Use JDK 17, Android SDK 36 and `./gradlew testDebugUnitTest lintDebug assembleRelease`. The Gradle wrapper pins its distribution checksum. GitHub Actions builds the unsigned release APK, runs tests, inventories bundled dependencies and runs native emulator checks on API 26 and 35. Release signing is performed with the owner's protected persistent key outside Git. See `TEST_REPORT.md` for completed evidence and limits.

No direct USB HID mode, BIOS/UEFI input, arbitrary control keys, silent updates or guaranteed background/network timing is claimed. Typing speed is subject to acknowledgement latency and receiver processing. UI uses Linux sender colors, bundled Fluent action images, compact cards, 6dp tabs and 4dp buttons. Native Android system splash is retained, followed by the two-second logo zoom/fade. About identifies Progressive Prateek (@indipranisha) and the repository.
