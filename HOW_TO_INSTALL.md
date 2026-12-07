# Install GhostKeys Sender on Android

Version **2.4.0** · branch `sender-android` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.4.0)

## Install or update the signed APK

1. Requires Android 12+ (API 31 or newer). Download `GhostKeys-2.4.0-android.apk` from the [2.4.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.4.0).
2. Verify its SHA-256 against SHA256SUMS.txt. Open the APK with your browser/file manager, allow that app to install unknown apps when prompted, and approve Install/Update.
3. Use an in-place update of the official package to retain settings and Keystore data. Old Preview packages are separate apps; stop them before reusing their SSH ports and remove them only after the regular app works. A different signing certificate cannot update the official package.
4. Open **GhostKeys Sender**. Its runtime and SSH dependencies are packaged; Python, Termux and a separate runtime download are not required. Sender QR scanning may need Google Play services and its first-use scanner module.

## Build from source

Use JDK 17, Android SDK/Build Tools 36 and the Gradle wrapper:

```sh
./gradlew testDebugUnitTest lintDebug assembleRelease
```

The source release APK is unsigned until signed with the owner’s protected release key or your own key. Keep private signing keys/passwords outside Git. See [signing/build details](SIGNING.md).

## Permissions and first run

For Network, configure the receiver’s SSH account/password and token and verify its host key. For QR scanning, allow the native scanner flow if requested; manual entry always works. For Bluetooth, grant Nearby Devices/Bluetooth permissions and pair a host supporting keyboard HID. Bluetooth works without a GhostKeys Receiver app. Transport settings remain saved when modes change.

## Upgrade and recovery

Back up settings and verify checksums before installing. In-place official updates preserve application identity and credentials. Do not uninstall to fix ordinary network errors. Public GitHub downloads require no token. Keep SSH/private signing keys outside the repository. If an old desktop updater refuses local edits, run the fresh role click installer once; it uses a new source cache and preserves your edited checkout. See [known issues](KNOWN_ISSUES.md).
