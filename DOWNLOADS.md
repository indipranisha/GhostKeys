# GhostKeys 2.1.2 — receiver-android

[Download installer/test package](https://github.com/indipranisha/GhostKeys/releases/tag/v2.1.2-android-receiver.1)

Install the **production-signed Android receiver candidate APK** from the receiver test release on Android 12+. Follow PHONE_TEST_INSTALL.md to enable/select the keyboard and configure an external SSH server on the same phone. This signed candidate is for testing; a different prior signing key can require uninstalling the old receiver and losing its settings.

Public downloads require no GitHub token. Desktop setup downloads dependencies from the Internet; it is not an offline or vendor-signed binary. Configuration and credential storage remain on your device.

## Terminal/source installation

```sh
git clone --branch receiver-android --single-branch https://github.com/indipranisha/GhostKeys.git
```

Follow [installation instructions](HOW_TO_INSTALL.md), [usage](HOW_TO_USE.md) and [known issues](KNOWN_ISSUES.md). Only the ten sender/receiver platform branches are maintained. Earlier branch heads are preserved as archive tags.

Signed receiver candidates use `GhostKeys-2.1.2-android-receiver.apk`. Future production packages retain the owner signing identity. About checks stable public receiver releases and opens an available download in your browser; Android performs installation signature checks. Old debug-signed test packages may need uninstalling first, removing their local settings/token.

Candidate builds are downloaded manually. Automatic update discovery deliberately offers only newer stable receiver releases.
