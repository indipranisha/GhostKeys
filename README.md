# GhostKeys iOS receiver — transport test candidate

**[Download and install GhostKeys](DOWNLOADS.md)**

Version 2.3.0. The custom keyboard now receives authenticated commands through an HTTPS relay on your Mac/Linux SSH host. The sender uses its existing SSH protocol against the relay. Remote input runs only while the keyboard is selected and explicitly enabled. Local keys work without network access.

[Transport setup and installation](TRANSPORT_SETUP.md) · [Tests](TEST_REPORT.md) · [Documentation](DOCUMENTATION.md)

The Release simulator app builds, installs and launches. Live simulator testing verified HTTPS remote insertion, repeated spaces, Return, wrong-letter correction and disconnect acknowledgement. Leaving the keyboard made the receiver unavailable. Python relay/TLS integration tests use the production Swift protocol code with a fixture input sink. Physical iPhone distribution requires your own Apple signing team; local Personal Team signing and core physical tests have passed. Simulator apps cannot be installed on phones. This is not a stable mobile release.

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in). Apache 2.0.

[Installed Sender/Receiver application names](APP_NAMING.md).

## Humanised batching across platforms

Character/Batch mode, 2–64 character jobs, receiver-side timing and retained read-only Humanise settings are described in [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). Update both endpoints to negotiate `humanised_batch_v2`; older Character connections remain supported. [iOS Sender and Receiver remain hardware untested](IOS_HARDWARE_TESTING.md).

Build evidence and limitations: [BATCH_BUILD_REPORT.md](BATCH_BUILD_REPORT.md).

[Release 2.3.0: installation, changes and validation limits](RELEASE_2.3.0.md).

## Latest iOS test publication

[Download the current iOS test build](DOWNLOADS.md) · [Verified physical tests and outstanding acceptance gates](IOS_PUBLICATION_2.3.0.md). This publication is a prerelease; application version remains 2.3.0.

[Signed test iPhone package and installation](SIGNED_INSTALL.md) — registered-device-only Personal Team provisioning, expires 13 December 2026.
