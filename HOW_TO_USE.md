# How to use GhostKeys Receiver

1. Complete [installation and permissions](HOW_TO_INSTALL.md). Open the correct Receiver in the unlocked target session. Keep its token/QR private.
2. Desktop receivers use the host’s SSH account; Android Receiver uses its built-in app-specific SSH account. iOS Receiver requires the separate trusted HTTPS relay described in [iOS Receiver transport setup](https://github.com/indipranisha/GhostKeys/blob/receiver-ios/TRANSPORT_SETUP.md).
3. On desktop/Android, copy the token or show the pairing QR. Copy/Refresh/View use icon buttons with tooltips/accessibility labels. Refresh rotates the token and invalidates the old connection; it does not rotate an OS SSH password. iOS relay tokens are managed on the relay host and imported into the selected keyboard; they cannot be rotated independently by the companion app.
4. Configure the Sender with the correct address, SSH/Receiver ports, account and token. Compare host-key fingerprints through a trusted channel. QR v1 does not include passwords or ports.
5. Use the Receiver oval to arm/disarm. The Network oval disconnects a current peer; it does not initiate a sender connection. Input requires a focused supported target; disarm/Stop cancels active work. An unavailable keyboard cannot receive.
6. Android must keep GhostKeys selected as its input method; start its built-in SSH server with the Built-in SSH oval. iOS must keep GhostKeys Keyboard selected, Full Access granted, and its Network oval connected to the relay. The iOS companion only checks relay setup; it does not claim the keyboard’s live connection/arming status.
7. Inspect sender-reported OS/device/version and acknowledged counters where supported. Desktop tray/menu-bar menus restore/minimize/quit; relaunching the installed shortcut restores the same instance. Mobile apps use their system lifecycle. Never assume keyboard state persists after OS process termination.

Tokens, input permissions and signing limits are described in [known issues](KNOWN_ISSUES.md) and the [feature matrix](FEATURE_MATRIX.md).
