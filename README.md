# GhostKeys iOS Receiver

**[Download and install GhostKeys](DOWNLOADS.md)**

Version 2.3.1. The custom keyboard now receives authenticated commands through an HTTPS relay on your Mac/Linux SSH host. The sender uses its existing SSH protocol against the relay. Remote input runs only while the keyboard is selected and explicitly enabled. Local keys work without network access.

[Transport setup and installation](TRANSPORT_SETUP.md) · [Tests](TEST_REPORT.md) · [Documentation](DOCUMENTATION.md)

The Release simulator app builds, installs and launches. Live simulator testing verified HTTPS remote insertion, repeated spaces, Return, wrong-letter correction and disconnect acknowledgement. Leaving the keyboard made the receiver unavailable. Python relay/TLS integration tests use the production Swift protocol code with a fixture input sink. Physical iPhone distribution requires your own Apple signing team; local Personal Team signing and core physical tests have passed. Simulator apps cannot be installed on phones. The signed IPA is a registered-device development build, distributed alongside the coordinated 2.3.1 release.

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in). Apache 2.0.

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
