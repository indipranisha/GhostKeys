# GhostKeys — Android receiver

Sent text remotely. Effortlessly!

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).

This branch contains the Android 12+ receiver with its own SSH server. The current **2.3.1 UI review build** reuses the Mac receiver design; the published stable download remains **2.2.0** until the UI build is released. **Termux is not required.** Existing GhostKeys 2.3.1 senders remain compatible; this receiver-only release does not change other platform builds.

## Built-in SSH — no Termux required

1. Install the signed regular receiver from [Downloads](DOWNLOADS.md), or use **About → Update** in an older regular receiver. Keep the existing app installed to preserve its settings.
2. Open **Settings → SSH account settings**. Choose an app-specific username, port (default **8022**) and password of 12–256 characters. Save. A blank password on later edits retains the existing password; Cancel discards the draft.
3. Tap **Start SSH** and allow notifications and, when requested on Android 17+, **Local Network** access. A persistent notification shows that the server is enabled and has a **Stop** action. The app never starts SSH automatically after boot or process death.
4. In your sender, use the phone's displayed Wi-Fi IPv4 address, this SSH username/password and SSH port, the receiver port, and the separate receiver token. Copy the host-key fingerprint and verify the sender's prompt.
5. Enable/select the GhostKeys keyboard, arm the receiver and focus a supported text field. Start sending from the sender.

The SSH login is **not** an Android/root/Termux account. It cannot open a shell, execute commands, transfer files or forward to another address/port. Only `direct-tcpip` to `127.0.0.1` at the configured GhostKeys Receiver Port is allowed. The HTTP receiver stays loopback-only and still requires its separate token.

The SSH host private key stays in Android Keystore. Passwords are stored as salted PBKDF2-HMAC-SHA256 verifiers, never plaintext. Stop SSH before editing login/port settings. Closing the receiver window does not stop an explicitly started foreground server; use **Stop SSH** or the notification's **Stop** action. Arming is independent of server lifecycle.

## Upgrade and migration

- Stable regular receiver: `dev.ghostkeys.receiver`, Receiver Port **8765** by default. Signed updates preserve the existing receiver token/settings; no automatic SSH account is created.
- Previous isolated test preview: `dev.ghostkeys.receiver.preview`, labelled **GhostKeys Receiver Preview**, Receiver Port **8766** by default, separate token/settings/host key. It does not replace your current keyboard or import credentials. Choose an unused SSH port such as **8023** if Termux still uses 8022.
- If you tested Preview, install the regular receiver separately, create its login and copy its own token. Preview settings are not imported. The regular Receiver Port defaults to **8765**, not Preview’s 8766; match the actual value displayed in your regular app.
- The embedded server has its own host key, different from Termux. During migration use a separate SSH port and verify the new fingerprint. Do not disable host-key verification or accept an unexplained changed key.

## Installation, permissions and known limits

[Install](HOW_TO_INSTALL.md) · [Use](HOW_TO_USE.md) · [Embedded SSH guide](EMBEDDED_SSH.md) · [Known issues](KNOWN_ISSUES.md) · [Tests](TEST_REPORT.md) · [All documentation](DOCUMENTATION.md).

Android permissions, input-method selection, Wi-Fi isolation and OEM battery management still apply. An SSH connection alone does not grant input into secure surfaces, firmware or fields that reject third-party keyboards. Keep a supported editor focused. SSH stop/start and keyboard focus changes end typing sessions without silently replaying text.

Licensed under [Apache 2.0](LICENSE); see [NOTICE](NOTICE) and [third-party notices](THIRD_PARTY_NOTICES.md).

## Receiver UI refinement (2.3.1 review build)

Navy/teal Mac receiver styling, the same pinned Lucide icon family as native Android vectors, a compact Settings/About/Quit header, confirmed-state status toggles and icon-only token controls. Keyboard and network setup now live in Settings. Read [the UI redesign and validation notes](UI_REDESIGN.md).

[Installed Sender/Receiver application names](APP_NAMING.md).

The entire Network/Receiver oval is clickable; Built-in SSH has one confirmed-state oval for Start/Stop. Pairing QR includes only IPv4, SSH username and the receiver token. Set SSH/Receiver ports separately and enter the password in the sender. About mirrors Android Sender, with inline creator links and compact update/repository actions.

## Humanised batching across platforms

Character/Batch mode, 2–64 character jobs, receiver-side timing and retained read-only Humanise settings are described in [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). Update both endpoints to negotiate `humanised_batch_v2`; older Character connections remain supported. [iOS Sender and Receiver remain hardware untested](IOS_HARDWARE_TESTING.md).

Build evidence and limitations: [BATCH_BUILD_REPORT.md](BATCH_BUILD_REPORT.md).

[Release 2.3.1: installation, changes and validation limits](RELEASE_2.3.1.md).

[Patch 2.3.1: fixes, installation and validation scope](RELEASE_2.3.1.md).
