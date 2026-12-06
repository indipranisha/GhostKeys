# Install Android receiver 2.2.0

## Download or update

Requires Android 12 or newer. [Download the regular receiver APK](https://github.com/indipranisha/GhostKeys/releases/download/v2.2.0/GhostKeys-2.2.0-android-receiver.apk) from the [stable release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.2.0), or open **About → Update** in an older regular receiver. Open the APK on the phone, allow **Install unknown apps** for the browser/file manager if Android asks, and confirm installation. No GitHub token is needed.

Install `GhostKeys-2.2.0-android-receiver.apk` over the existing regular receiver; do not uninstall first. The owner signing certificate is unchanged, preserving that app's private token/settings and any built-in SSH account. Incompatible old debug signatures may require uninstalling only that old test receiver, losing its local data. Do not uninstall the sender to fix a receiver signature mismatch.

## Set up the built-in SSH server

1. Open **GhostKeys Receiver → Built-in SSH server → Settings**. Choose an app-specific username and a strong password of 12–256 characters; confirm it. No phone/root/Termux account is used.
2. Choose a free SSH port (default **8022**; use **8023** if an existing server already uses 8022), then **Save**. Leave both password boxes blank on later edits to retain the current password. Cancel preserves saved settings.
3. Tap **Start SSH**. Allow notifications and, where requested, **Local Network** access. The ongoing notification provides a Stop action. No root or Accessibility permission is needed. SSH never starts automatically at boot.
4. Enable GhostKeys through **Enable keyboard** in Android's input-method settings, then select it through **Choose keyboard**. Read Android's keyboard warning. Use your usual keyboard to enter setup credentials, then switch back to GhostKeys for receiving.
5. In your sender, enter the phone's Wi-Fi IPv4 address, the login/SSH port configured above, **Receiver Port 8765** by default, and the regular app's receiver token. Match the actual saved Receiver Port. Compare **Copy host-key fingerprint** against the sender's trust prompt.
6. Arm the receiver and focus a supported editor; send a short test with spaces and line breaks. **Termux is not required or used by this setup.**

## Moving from the isolated Preview

Preview and regular receiver are separate apps. Install the regular APK; create its account, copy its own token and select the regular **GhostKeys Receiver** keyboard. Do not copy passwords into QR codes or bypass host-key verification. Preview's Receiver Port is normally **8766**; the regular app defaults to **8765**. Use the value shown in the regular app. Stop Preview SSH before reusing its SSH port. You can keep Preview stopped until the regular setup works; uninstalling Preview later removes only Preview data.

## Moving from an external SSH server

Keep the previous connection available until the built-in server works. Use a different SSH port for the built-in server and verify its new host-key fingerprint. Set the app-specific username/password in the sender instead of the former account. You can stop the external server once the built-in connection is verified; it is no longer a prerequisite.

See [SSH setup and troubleshooting](EMBEDDED_SSH.md) and [known issues](KNOWN_ISSUES.md). Do not expose the SSH port through your Internet router.

## Build from source

Requires JDK 17 and Android SDK 36: `./gradlew :app:testDebugUnitTest :app:lintDebug :app:assembleRelease`. This produces an unsigned regular release APK; sign with your own private key for personal distribution. The optional development-only isolated package uses `-PghostkeysReceiverPreview=true`. Owner signing keys are never stored in Git.

For the published 2.2.0 UI, the SSH account button is labelled **Settings** inside the Built-in SSH section. In the 2.2.1 UI review build, use the header gear → **SSH account settings**. Keyboard Enable/Choose, Receiver Port and host-key fingerprint actions are also in the header Settings window.

After updating, Android may reselect its standard keyboard. Choose GhostKeys again if the receiver is unavailable, and Start SSH if it is stopped. Updates preserve the account/token/host key but do not automatically arm input or restart the server.

## Humanised batch mode

Update both role branches and reconnect to negotiate receiver-paced jobs. In the sender, use the Batch tab to choose Character or Batch and 2–64 characters. Humanise remains active but read-only in Batch mode. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). [iOS hardware testing is outstanding](IOS_HARDWARE_TESTING.md).
