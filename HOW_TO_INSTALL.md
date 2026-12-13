# Install GhostKeys Receiver on Android

**Historical hardware evidence: iOS Sender and Receiver 2.5.1 passed the documented exact-text workflows on 11 December 2026. The 2.6.0 release preserves that logic; no fresh physical-device pass is implied.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

**Complete guide:** [installation, permissions, connection, usage and troubleshooting](INSTRUCTIONS.md) · [all ten builds](BUILD_GUIDE.md).

Version **2.6.0** · branch `receiver-android` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0)

## Install or update the signed APK

1. Requires Android 12+ (API 31 or newer). Download `GhostKeys-2.6.0-android-receiver.apk` from the [2.6.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0).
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

## Controls, profiles and offline help

[Candidate controls and connection profiles](CONTROLS_AND_PROFILES.md) · [Help knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Keyboard shortcuts](SHORTCUTS.md) · [Metrics and privacy](googleanaytics.md).

These controls are included in 2.6.0. Use this role’s download and installation instructions; review platform-specific permissions and verification limits before typing.

## Version 2.6.0 changes

Version 2.6.0 includes the fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). [Historical candidate evidence](CROSS_PLATFORM_VALIDATION.md) retains its original dates and scope; consult the 2.6.0 release records for final CI, signing and package verification. Physical-platform limits are explicit in the release notes.

### Installing version 2.6.0

Download the role-specific setup from [Downloads](DOWNLOADS.md), verify SHA256SUMS.txt, then use the click installer or documented terminal installation above. Desktop packages install their online dependencies; macOS setup PKGs are unsigned online bootstrap packages. Preserve the extracted source folder when required for future updates. `prepare_candidate.py` remains an optional developer snapshot tool, not the stable installer.
