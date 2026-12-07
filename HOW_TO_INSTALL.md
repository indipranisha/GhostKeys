# How To Install

See [transport setup](TRANSPORT_SETUP.md) for installation, Full Access permission, HTTPS/SSH configuration, operation and known issues. The remote transport is implemented and simulator-tested; core physical-device connection and exact-text tests have passed; wider coverage limits remain documented.

## Install the signed iPhone build

[Download the 2.3.1 Receiver IPA](https://github.com/indipranisha/GhostKeys/releases/download/v2.3.1/GhostKeys-2.3.1-receiver-ios-development-signed.ipa). Follow [signed installation](SIGNED_INSTALL.md) for checksum verification, extraction, Developer Mode and device installation. This Personal Team build only installs on the registered test iPhone and expires 14 December 2026 around 01:58 IST. A different phone requires rebuilding with your own signing team. Installing over the existing app preserves its data; do not uninstall first.

## Humanised batch mode

Update both role branches and reconnect to negotiate receiver-paced jobs. In the sender, use the Batch tab to choose Character or Batch and 2–64 characters. Humanise remains active but read-only in Batch mode. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). [Verified physical tests and remaining coverage limits](IOS_HARDWARE_TESTING.md).
