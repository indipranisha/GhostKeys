# How to use GhostKeys Sender

1. Start a compatible Receiver in a supported focused text field. In Network mode its SSH host must be reachable and allow the loopback Receiver Port forward. Android Receiver supplies its own SSH account; iOS Receiver uses the Mac/Linux relay host account.
2. Open Settings, enter the receiver address, SSH username/password or supported key, receiver token and the actual ports, then Save. Confirm the host fingerprint/key through a trusted channel. Mobile QR import fills username/IP/token only; inspect ports and enter the SSH password separately. Cancel leaves the active settings intact.
3. Tap/click the **Network** oval to connect, then **Receiver** to arm. Green is shown only after success; grey unavailable disables arming. A connected SSH daemon alone does not prove Receiver availability.
4. Paste the exact text. Use Cut, Copy, Paste, Select all, Undo, Redo or Clear; counts update while editing. Do not send sensitive text to an unverified destination.
5. **Timing:** choose 1–800 WPM (standard five-character words) and a millisecond countdown. **Humanise:** configure fixed/random N-character intervals, millisecond pause bounds and corrected mistakes. **Batch:** choose Character or Batch and size 2–64. Batch retains saved Humanise values but editing them requires Character mode.
6. Focus the intended receiver editor and Start/Resume. Live highlight follows acknowledged text. Pause/Resume retains position; Stop ends this send. Review the target after any uncertain acknowledgement; the app never automatically replays it.
7. Check compact connection/acknowledged text statistics. Disarm/disconnect when finished. Desktop tray/menu-bar restoration uses the installed launcher or tray menu. iOS uses End session and the app switcher.

Bluetooth sending is currently Android-only. Configure it in Settings, select/pair a compatible host, and use its Bluetooth status oval. HID depends on the phone/profile/host and keyboard layout; it does not need a network Receiver app. [Platform matrix](FEATURE_MATRIX.md) · [troubleshooting](KNOWN_ISSUES.md).
