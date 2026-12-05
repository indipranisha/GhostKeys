# Android sender 2.1.0 preview

This is a test build of the Android sender. It installs as **GhostKeys Preview** (`dev.ghostkeys.sender.preview`) alongside the official GhostKeys app (`dev.ghostkeys.sender`). It has separate settings and Android Keystore data. Your official installation and its saved connection are not changed.

Download `GhostKeys-2.1.0-android-sender-preview.apk` from the [Android preview prerelease](https://github.com/indipranisha/GhostKeys/releases/tag/v2.1.0-android-preview.1). Open the APK on an Android 12 or newer phone and approve the system's install-from-this-source prompt if requested. Launch **GhostKeys Preview** from the app drawer, enter the receiver details again, and test. Install this APK manually; the preview intentionally does not check for or install official updates. To remove the preview, uninstall **GhostKeys Preview**, leaving the official app installed.

The preview APK is signed with a separate testing certificate, not the official app's certificate. It cannot replace the installed official app or preserve that app's settings as an update. The original production signing key is required for an in-place update to the official package. Do not uninstall the official app merely to test this preview. Physical Bluetooth HID pairing, repeated sessions and cross-device typing remain to be verified on actual hardware.

To build the preview from this branch, use JDK 17 and Android SDK 36, then run `./gradlew -PghostkeysPreview=true :app:assembleRelease`. The resulting APK is unsigned. Signing requires a separate preview key; never commit a private key or password. A normal build without `-PghostkeysPreview=true` retains the official application ID and release behavior.
