# GhostKeys — iOS sender

**[Download and install GhostKeys](DOWNLOADS.md)**

**Version 2.3.1.** This branch contains the iPhone and iPad sender only. It sends text to a GhostKeys receiver over an authenticated SSH connection. It does not make the phone a Bluetooth or USB keyboard. GhostKeys is open source under Apache 2.0; preserve the attribution in [NOTICE](NOTICE).

## Build and install

Requirements: Xcode 26.6, iOS 16 or newer, a reachable receiver with SSH password authentication and TCP forwarding enabled, and the receiver token. Install XcodeGen (`brew install xcodegen`), run `xcodegen generate`, open `GhostKeysSender.xcodeproj`, select your device and signing team, then Build and Run. For a simulator-only build, run:

```sh
xcodebuild -project GhostKeysSender.xcodeproj -scheme GhostKeysSender -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=YES CODE_SIGN_IDENTITY=- build
```

Apple device installation generally requires your own valid signing identity. A [development-signed test IPA](SIGNED_INSTALL.md) is available for the registered test iPhone only; it expires 14 December 2026 at approximately 01:58 IST.

## Connect and send

1. Start a compatible receiver and its SSH server. Focus a text field on the receiver and grant any required input permission.
2. In Settings, enter the receiver IPv4 address, SSH port, username and password, receiver token, receiver port, and the receiver SSH host's **complete OpenSSH public key**. Verify that key through a trusted channel. The app rejects a changed key.
3. Save, tap Network to connect, then tap Receiver to arm. Paste text, set the typing options, and tap Send. Pause/Resume keeps its place; Stop ends the current send.

The password and token use the device Keychain with the This Device Only accessibility class. The receiver uses a bearer token inside the SSH connection. Spaces and line breaks are sent as individual receiver key operations. Timing and Humanise settings are independent. The app requires a foreground connection; iOS may suspend it when it enters the background.

## Known limits and validation

Simulator and unsigned device-target compilation passed. Native SSH password authentication, pinned-host verification, forwarding, text requests and changed-key rejection passed against an isolated recording fixture. Simulator Keychain persistence and rejected-settings isolation tests passed. Physical signing and targeted UI checks passed. Core physical exact-destination interoperability passed on 7 December 2026; broader accessibility and lifecycle acceptance remain open. Password authentication and validated QR import are implemented; SSH key authentication is not implemented. A compatible receiver must support `persistent_arming_v2`, `remote_arm`, `transfer_stats_v1` and `corrected_key`. See [TEST_REPORT.md](TEST_REPORT.md). The signed IPA is a registered-device development build, distributed alongside the coordinated 2.3.1 release.

## Documentation

[All guides](DOCUMENTATION.md) · [Install](HOW_TO_INSTALL.md) · [Use](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md)

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).

[Install the simulator test build or build for an iPhone](TEST_BUILD_INSTALL.md).

[Installed Sender/Receiver application names](APP_NAMING.md).

## Humanised batching across platforms

Character/Batch mode, 2–64 character jobs, receiver-side timing and retained read-only Humanise settings are described in [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). Update both endpoints to negotiate `humanised_batch_v2`; older Character connections remain supported. [Physical iOS validation results](IOS_HARDWARE_TESTING.md).

Build evidence and limitations: [BATCH_BUILD_REPORT.md](BATCH_BUILD_REPORT.md).

[Release 2.3.1: installation, changes and validation limits](RELEASE_2.3.1.md).

## Latest iOS test publication

[Download the current iOS test build](DOWNLOADS.md) · [Verified physical tests and remaining coverage limits](IOS_HARDWARE_TESTING.md). The coordinated 2.3.1 release includes restricted development-signed iOS test packages.

[Signed test iPhone package and installation](SIGNED_INSTALL.md) — registered-device-only Personal Team provisioning, expires 14 December 2026 at approximately 01:58 IST.

Latest local validation: Character and Batch/Humanise text matched exactly on the physical iPhone in both directions. See [current hardware results](IOS_HARDWARE_TESTING.md) and [the detailed test report](TEST_REPORT.md). Temporary test trust and services were removed after validation.

[Patch 2.3.1: fixes, installation and validation scope](RELEASE_2.3.1.md).
