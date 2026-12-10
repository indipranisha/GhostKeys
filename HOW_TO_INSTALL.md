# Install GhostKeys Receiver on Android

**Complete guide:** [installation, permissions, connection, usage and troubleshooting](INSTRUCTIONS.md) · [all ten builds](BUILD_GUIDE.md).

Version **2.5.0** · branch `receiver-android` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.5.0)

## Install or update the signed APK

1. Requires Android 12+ (API 31 or newer). Download `GhostKeys-2.5.0-android-receiver.apk` from the [2.5.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.5.0).
2. Verify its SHA-256 against SHA256SUMS.txt. Open the APK with your browser/file manager, allow that app to install unknown apps when prompted, and approve Install/Update.
3. Use an in-place update of the official package to retain settings and Keystore data. Old Preview packages are separate apps; stop them before reusing their SSH ports and remove them only after the regular app works. A different signing certificate cannot update the official package.
4. Open **GhostKeys Receiver**. Its runtime and SSH dependencies are packaged; Python, Termux and a separate runtime download are not required.

## Build from source

Use JDK 17, Android SDK/Build Tools 36 and the Gradle wrapper:

```sh
./gradlew testDebugUnitTest lintDebug assembleRelease
```

The source release APK is unsigned until signed with the owner’s protected release key or your own key. Keep private signing keys/passwords outside Git. See [signing/build details](EMBEDDED_SSH.md).

## Permissions and first run

Open header Settings → SSH account settings; choose your own app-specific username/password (12–256 characters) and SSH port (normally 8022). Save, then use the Built-in SSH oval to start the foreground server. Allow notifications and Local Network if requested. Under header Settings, enable/select GhostKeys Receiver as an input method; read Android’s keyboard warning. No root, Accessibility Service or Termux is required. Arm only for the intended target field.

## Upgrade and recovery

Use About → Update or download the matching official signed APK. Android requires normal install-source and installer confirmation; a different signature cannot update the app. Preview and production packages/settings are separate. Stop and disconnect before upgrading. Do not uninstall just to resolve networking or a signing mismatch. Uninstalling can remove app data/Keystore material; Receiver users should stop its service and switch keyboards before removal.

## Candidate controls, profiles and offline help

[Candidate controls and connection profiles](CONTROLS_AND_PROFILES.md) · [Help knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Keyboard shortcuts](SHORTCUTS.md) · [Metrics and privacy](googleanaytics.md).

This candidate remains unpublished pending cross-platform validation. Existing installation instructions continue to describe the published release.

## Unpublished cross-platform candidate

The local 10 December 2026 candidate includes the parity fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). Its version metadata remains 2.5.0; it is not the published 2.5.0 build. See [validation and remaining release gates](CROSS_PLATFORM_VALIDATION.md). No stable release is published until cross-platform acceptance is complete.

### Installing this local candidate

Use the separate preview/debug-signed APK for local testing alongside the stable app. An unsigned release APK cannot update the stable application; final signing must use the existing production key. Do not uninstall the stable app to work around signature validation. Read [the candidate report](PARITY_FIXES_AND_TESTING.md) before installation. The application remains an unpublished candidate, and its public updater will not offer these local changes.
