# Known issues and troubleshooting

For the current role-specific walkthrough, use [the complete instructions](INSTRUCTIONS.md), including [troubleshooting](INSTRUCTIONS.md#connection-checks-and-troubleshooting), [platform limits](INSTRUCTIONS.md#limits-and-safe-use) and [unpublished candidate differences](INSTRUCTIONS.md#unpublished-candidate-differences).

## Connection and authentication

- A reachable IP is required. Use the same trusted LAN; hotspots/guest Wi-Fi/VPN local-network blocking or AP isolation can block peers. A successful ping does not prove the SSH port is open.
- Set the SSH port to the actual server: desktop commonly 22, built-in Android commonly 8022. Receiver Port is a different loopback service, usually 8765. Keep the receiver running and verify local TCP forwarding is permitted.
- “Connection refused” means check the server/listener and port; a timeout/no-route error means check reachability and firewall. “Administratively prohibited” means inspect SSH forwarding policy and destination restrictions. Do not enable unrestricted forwarding to fix it.
- Verify SSH host keys through a trusted channel. Never disable host-key verification to bypass a changed-key warning. A receiver token is independent of an SSH password. Never publish either.
- After ambiguous acknowledgement, inspect the target before reconnecting. Stop and reconnect do not automatically replay uncertain text.

## QR and credentials

- QR v1 is IPv4-only. Desktop Receivers refresh discovery and allow an optional QR pairing IPv4 override; choose the reachable LAN IPv4 rather than `—`, loopback or an IPv6 address.
- QR holds username/IP/token only. Enter SSH password and the correct ports yourself. Manual settings entry is always supported.
- Android Sender: when host/port/username changes, explicitly re-enter the password or select/import credentials for that exact destination. Retyping the same password is accepted. Save applies the draft; Cancel preserves active settings.

## Desktop updates and installation

- Current updates preserve edited files, untracked files and local commits by installing an isolated official snapshot. An older installed updater may need the fresh role installer once before it can update itself. Keep source folders and private credential storage.
- Linux/macOS click installers create a fresh source cache. Windows click installers also avoid modifying an old cache. Do not run desktop GUIs as root/administrator to solve ordinary input permissions.
- Desktop setup archives and bootstrap scripts download dependencies. macOS PKGs are unsigned online setup packages. No notarized macOS application, signed Windows EXE/MSI or offline desktop bundle is claimed.
- If tray support is unavailable, minimize falls back to the window/taskbar; use the installed launcher to restore the single app instance. A Linux tray needs a compatible desktop/AppIndicator provider.

## Input behavior and validation limits

Host keyboard layout, autocorrect, smart punctuation and application formatting can transform text. Test repeated spaces/newlines in a plain editor. Secure desktops/login fields, firmware/UEFI and applications forbidding synthetic/custom keyboard input are outside the supported target surface. No USB HID mode is provided.

The previous 2.3.1 CI/build evidence remains historical. The 2.5.1 validation report identifies freshly executed checks and reusable transport evidence. New UI and local controls do not imply fresh physical acceptance on every OS/device. [Test evidence](TEST_REPORT.md) · [feature matrix](FEATURE_MATRIX.md).

## iOS Receiver

Add GhostKeys Keyboard under Settings → General → Keyboard → Keyboards and enable Allow Full Access for its network transport. Configure a trusted HTTPS relay on your Mac/Linux SSH host, allow Local Network after the foreground relay check, copy the keyboard relay settings, select the keyboard in a target field, then use Paste relay and its Network oval. Its Receiver oval controls local arming. The iPhone does not run SSH and cannot receive into secure fields or apps blocking custom keyboards.

iOS development profiles still expire. Sender and Receiver 2.5.1 are now hardware-tested for the [documented exact-text workflows](IOS_HARDWARE_VALIDATION_2.5.1.md). This closes the blanket hardware-untested status, but does not certify all UI controls, QR-camera behavior, third-party targets, background/reconnection paths or iOS devices. The temporary test relay and trust were removed; configure a trusted HTTPS relay for normal Receiver use.
