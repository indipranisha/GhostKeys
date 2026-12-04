# Pairing and safety

The receiver token, SSH username and IPv4 address may be shown as a QR for Android sender import. The QR contains no SSH password, private key or port. A scanned QR fills only an unsaved Android settings draft; review it, enter credentials for the destination, then Save. First SSH connection still requires independent host-key verification. Keep the QR and token private, and refresh the token if exposed.

Arm the receiver only when ready. Emergency stop disarms it. The receiver captures a target identity at the start of typing and ends the session if focus changes before another key; confirm the target before starting again. The optional auto-disarm timeout defaults to off. A lost acknowledgement is never replayed automatically.

Bluetooth HID mode is Android-only and does not use the SSH receiver. Pair the target in Android settings, grant Nearby devices permission and keep GhostKeys foreground. It submits US-keyboard key events but cannot confirm the target text or enforce the SSH receiver focus guard. Unsupported Unicode is rejected before typing.
