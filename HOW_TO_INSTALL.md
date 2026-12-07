# Install Android sender

1. Download `GhostKeys-2.3.1-android.apk` from [public Releases](https://github.com/indipranisha/GhostKeys/releases/tag/v2.3.1) on Android 12+.
2. Open the APK and allow installation from the browser or file manager when Android asks. Review and confirm **Update**. Do not uninstall the previous official sender: installation retains its encrypted settings and trusted SSH hosts.
3. Open GhostKeys, use Settings to choose Network or Bluetooth, and configure the destination. Receiver token, username and address may be entered manually or imported by QR; SSH passwords are entered separately.
4. Network mode needs a reachable SSH server and receiver. Bluetooth mode needs platform Bluetooth/Nearby Devices permission and a compatible host; it does not use SSH or require a receiver app.
5. About → Update discovers compatible newer stable APKs from public GitHub. The signature, package ID, version and digest are verified before Android asks you to install. No GitHub token is required.

Preview packages have a separate app ID and settings. They cannot replace or automatically migrate the original app. Hardware-specific Bluetooth limits and hotspot isolation are described in KNOWN_ISSUES.md.

For source builds use JDK 17 / SDK 36 and `./gradlew testDebugUnitTest lintDebug assembleRelease`. Signing is performed outside the repository as documented in SIGNING.md.

## Humanised batch mode

Update both role branches and reconnect to negotiate receiver-paced jobs. In the sender, use the Batch tab to choose Character or Batch and 2–64 characters. Humanise remains active but read-only in Batch mode. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). [iOS hardware testing is outstanding](IOS_HARDWARE_TESTING.md).
