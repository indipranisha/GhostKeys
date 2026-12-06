# GhostKeys 2.1.2 — sender-android

[Download the official Android sender APK](https://github.com/indipranisha/GhostKeys/releases/tag/v2.1.2)

Download **GhostKeys-2.1.2-android.apk** from the stable release. On Android 12+, open it and approve the system installation prompt. Install over the existing official GhostKeys app; do not uninstall it first. The production application ID and signing certificate are preserved. A preview installation is a separate app with separate settings. Public downloads and update checks need no GitHub token.

APK installation does not require Git, Python or Android Studio. Build tools below are needed only when compiling from source. Saved credentials remain on your device in Android Keystore-backed storage.

## Terminal/source installation

```sh
git clone --branch sender-android --single-branch https://github.com/indipranisha/GhostKeys.git
```

Follow [installation instructions](HOW_TO_INSTALL.md), [usage](HOW_TO_USE.md) and [known issues](KNOWN_ISSUES.md). Only the ten sender/receiver platform branches are maintained. Earlier branch heads are preserved as archive tags.
