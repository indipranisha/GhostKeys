# Install GhostKeys Receiver on Android

Version **2.4.0** · branch `receiver-android` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.4.0)

## Install or update the signed APK

1. Requires Android 12+ (API 31 or newer). Download `GhostKeys-2.4.0-android-receiver.apk` from the [2.4.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.4.0).
2. Verify its SHA-256 against SHA256SUMS.txt. Open the APK with your browser/file manager, allow that app to install unknown apps when prompted, and approve Install/Update.
3. Use an in-place update of the official package to retain settings and Keystore data. Old Preview packages are separate apps; stop them before reusing their SSH ports and remove them only after the regular app works. A different signing certificate cannot update the official package.
4. Open **GhostKeys Receiver**. Its runtime and SSH dependencies are packaged; Python, Termux and a separate runtime download are not required. Sender QR scanning may need Google Play services and its first-use scanner module.

## Build from source

Use JDK 17, Android SDK/Build Tools 36 and the Gradle wrapper:

```sh
./gradlew testDebugUnitTest lintDebug assembleRelease
```

The source release APK is unsigned until signed with the owner’s protected release key or your own key. Keep private signing keys/passwords outside Git. See [signing/build details](EMBEDDED_SSH.md).

## Permissions and first run

Open header Settings → SSH account settings; choose your own app-specific username/password (12–256 characters) and SSH port (normally 8022). Save, then use the Built-in SSH oval to start the foreground server. Allow notifications and Local Network if requested. Under header Settings, enable/select GhostKeys Receiver as an input method; read Android’s keyboard warning. No root, Accessibility Service or Termux is required. Arm only for the intended target field.

## Upgrade and recovery

Back up settings and verify checksums before installing. In-place official updates preserve application identity and credentials. Do not uninstall to fix ordinary network errors. Public GitHub downloads require no token. Keep SSH/private signing keys outside the repository. If an old desktop updater refuses local edits, run the fresh role click installer once; it uses a new source cache and preserves your edited checkout. See [known issues](KNOWN_ISSUES.md).
