# Android sender known issues

- Network mode needs a reachable SSH server; hotspot client isolation may block peers.
- Bluetooth HID availability and pairing depend on the phone and host OS. Physical hardware testing remains limited to the documented evidence.
- Signed updates preserve the existing application ID and production signing certificate. The owner key has been located and its certificate verified; no key or password is distributed with the APK or source.
- QR scanning requires compatible Google Play services and can require its first-use scanner module download. Manual connection entry remains available.
- Preview builds use a separate application identity and settings. They do not migrate to the production app automatically.

See SIGNING.md, HOW_TO_INSTALL.md and TEST_REPORT.md. The Android 12+ emulator and real signed-upgrade gates must pass before the official APK is published.

## “Enter credentials for this destination before saving”

Fixed in 2.3.1: after editing the destination host, SSH port or username, explicitly enter its password/passphrase, import its private key, or choose its saved credentials. Re-entering the same password value is valid, including when changing the username to `hid`. Merely carrying an old password into a different destination is still rejected. No specific username or password is banned. Cancel retains the previous settings; Save applies the draft.
