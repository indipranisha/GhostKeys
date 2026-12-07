# Use iOS sender

Open Settings. Enter the receiver SSH host, SSH port, username/password, receiver port and current receiver token. Paste the complete trusted OpenSSH host public-key line, verified through a trusted channel; a fingerprint alone is not the key. Save, connect using the Network control, arm the receiver, enter text and set typing preferences. Focus the destination on the receiver before Send. On a connection/acknowledgement error, review the text before restarting. The current test sender supports SSH password authentication and supported Ed25519/ECDSA host keys. [Test installation](TEST_BUILD_INSTALL.md).

## Humanised batch mode

Update both role branches and reconnect to negotiate receiver-paced jobs. In the sender, use the Batch tab to choose Character or Batch and 2–64 characters. Humanise remains active but read-only in Batch mode. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). [Verified physical tests and remaining coverage limits](IOS_HARDWARE_TESTING.md).

## iOS Sender editing and session controls

The Sender has an icon toolbar for Cut, Copy, Paste, Select all, Undo, Redo and Clear. Select text before cutting; Copy copies the selection, or the whole document if nothing is selected. Paste uses the iOS clipboard permission flow. Clear can be undone. Swipe the toolbar horizontally on narrow displays to reach every action. VoiceOver labels identify each icon.

Typing locks Cut, Paste, Undo, Redo and Clear so the source cannot change during a send. Copy and selection remain available. Acknowledged text is highlighted during playback, and counts update when the document changes.

Timing, Humanise and Batch are preference panels, not mutually exclusive typing behaviours. Saved Humanise settings remain active in Batch mode; select Character mode to edit them. The existing limits remain 1–800 WPM and 2–64 characters per batch.

The red power icon opens **End session**. Confirming stops typing and disconnects without discarding the editor. iOS does not provide an app-controlled Quit operation; use the app switcher to close the application.

Speed and start countdown are in **Timing**. Pause and Stop remain visible when idle, and become enabled only during an applicable active send. The last card shows sender/receiver IP addresses, SSH/receiver ports, acknowledged text totals and average B/s, characters/s, words/s, characters/min and words/min. These are text-delivery rates, not SSH traffic volume.

In Settings, field labels remain visible after values have been entered. The QR icon opens Apple's native camera scanner, requesting Camera permission only when opened. Supported GhostKeys receiver QR codes fill the IPv4 address, SSH username and receiver token in the draft. They cannot import passwords or SSH trust keys, and do not connect automatically. Cancel discards the draft; Save applies it. If Camera access is denied or scanning is unsupported, enter the fields manually.

## Dismiss the keyboard

Use **Done** above the keyboard to return to the full Sender controls. The editor uses a native keyboard accessory; numeric preference fields use the standard iOS keyboard toolbar. This makes Send, Pause and Stop accessible without opening Settings.
