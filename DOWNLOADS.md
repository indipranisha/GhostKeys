# GhostKeys 2.1.2 — sender-android

[Download installer/test package](https://github.com/indipranisha/GhostKeys/releases/tag/v2.1.2-mobile-test.1)

Install the separately labelled **Android sender preview APK** from the mobile test release. It installs beside the original app and does not migrate credentials. The original production signing key is unavailable, so this is not an in-place upgrade of the official sender. Android 12+ is required.

Public downloads require no GitHub token. Desktop setup downloads dependencies from the Internet; it is not an offline or vendor-signed binary. Configuration and credential storage remain on your device.

## Terminal/source installation

```sh
git clone --branch sender-android --single-branch https://github.com/indipranisha/GhostKeys.git
```

Follow [installation instructions](HOW_TO_INSTALL.md), [usage](HOW_TO_USE.md) and [known issues](KNOWN_ISSUES.md). Only the ten sender/receiver platform branches are maintained. Earlier branch heads are preserved as archive tags.
