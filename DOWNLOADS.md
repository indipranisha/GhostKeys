# GhostKeys Android receiver 2.2.0 stable

[Download the signed regular receiver APK](https://github.com/indipranisha/GhostKeys/releases/download/v2.2.0/GhostKeys-2.2.0-android-receiver.apk) · [Release notes and checksums](https://github.com/indipranisha/GhostKeys/releases/tag/v2.2.0)

Android 12 or newer. No Termux, root or GitHub token is required. Existing regular receivers can discover this release through **About → Update**; Android asks you to confirm installation. The updater does not silently install apps.

Install over your existing owner-signed regular receiver to preserve its private token/settings. The stable package is `dev.ghostkeys.receiver`, default Receiver Port **8765**. The old isolated Preview app is a different package, with separate settings/token/host key and default Receiver Port **8766**. It does not become the regular app through an update. No Preview APK is needed for normal use.

See [installation and migration](HOW_TO_INSTALL.md), [built-in SSH setup](EMBEDDED_SSH.md), [usage](HOW_TO_USE.md), [known issues](KNOWN_ISSUES.md) and [test evidence](TEST_REPORT.md). The release includes the APK signing certificate fingerprint, SHA-256 checksums and source/build verification.
