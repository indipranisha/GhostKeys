# Install Android receiver 2.2.0 preview

Use Android 12 or newer. Download the signed APK from [receiver preview releases](https://github.com/indipranisha/GhostKeys/releases/tag/v2.2.0-android-receiver.1).

- `GhostKeys-2.2.0-android-receiver.apk` updates the normal owner-signed receiver while preserving its token/settings. Do not uninstall first. Earlier incompatible debug signatures may require uninstalling only that old test receiver, losing its local data.
- `GhostKeys-2.2.0-android-receiver-preview.apk` installs separately as **GhostKeys Receiver Preview**, with new private settings and Receiver Port 8766. Use this for isolated testing alongside the current app. It cannot upgrade the normal receiver.

Open the APK on the phone and review Android's installation confirmation. New permissions include the visible foreground-service notification, network state and applicable Local Network access. Grant requested notifications/Local Network when you choose Start SSH. The app does not grant its own keyboard permission.

Set SSH username/password in the receiver's Settings, select a free SSH port and Start SSH. See [built-in server setup](EMBEDDED_SSH.md). Enable/select the matching GhostKeys keyboard, arm it and focus an editor before sending text. No Termux or root is needed.

Source builds require JDK 17 and SDK 36: `./gradlew testDebugUnitTest lintDebug assembleRelease`. For the separate app add `-PghostkeysReceiverPreview=true`. Private signing keys remain outside Git.
