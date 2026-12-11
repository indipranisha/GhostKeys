# How to use GhostKeys Sender on Android

[Complete instructions](INSTRUCTIONS.md) · [Install and grant permissions](HOW_TO_INSTALL.md) · [All ten builds](BUILD_GUIDE.md)

## Send text step by step

1. Complete the destination Receiver's own guide and keep both applications running. For iOS Receiver, start its trusted relay and selected keyboard first.
2. Open Sender Settings, enter the real connection values, then **Save**. Cancel retains the active settings. Choose Network mode; its underlying transport is SSH.
3. Connect with the Network oval/control. Verify the host fingerprint/key through the Receiver or trusted host terminal. Confirm Receiver availability, then use the Receiver oval to arm it.
4. Paste a short disposable sample containing repeated spaces and a newline. Cut, Copy, Paste, Select all, Undo, Redo and Clear operate on the editor; controls may be text buttons on desktop or accessible icons on mobile.
5. In **Timing**, set 1–800 WPM and the start countdown in milliseconds. In **Humanise**, set fixed/random character intervals, min/max pauses in milliseconds and corrected mistakes. Interval **0 disables pauses**. A zero countdown starts without a focus-switch delay.
6. In **Batch**, select Character or Batch. Published 2.5.1 accepts **2–128 characters**, default **16**. Humanise timing is applied at the receiver during Network batching, avoiding a round trip for every character. Humanise values are retained while its controls are read-only in Batch mode; switch to Character to edit them. Older receivers may negotiate a 64-character cap.
7. Focus the destination, then **Start/Resume**. Acknowledged highlighting follows completed input operations. **Pause** retains the current session position; **Start/Resume** continues it. **Stop** ends the send; compare the destination before starting again after an error.
8. Compare the exact destination sample, including spaces, Return and Unicode. Review acknowledged transfer statistics separately from editor word/character/space/sentence counts. When finished, Stop, Disarm and Disconnect.

Only confirmed operations should produce connected/armed status. Grey/unavailable cannot be armed from the Sender. Keep the receiver focused; editor changes are blocked while playback owns a snapshot. Do not continue sending into an unexpected target.

### Optional Bluetooth mode — Android Sender only

Select Bluetooth in Settings; Network/SSH settings remain stored. Pair the phone with the destination through the normal system Bluetooth settings, choose that device in GhostKeys, and keep Sender foreground. The destination sees a Bluetooth HID keyboard/phone pairing; no GhostKeys Receiver or SSH password/token is used in this mode. Phone/OS HID support is required and other HID apps can conflict with registration. Choose the appropriate host keyboard layout (US/ANSI where applicable) and follow the host's normal keyboard-identification UI.

Bluetooth supports this app's limited US keyboard character mapping, not arbitrary Unicode. The app validates unsupported text. Bluetooth statistics describe locally submitted HID reports, **not receiver-confirmed destination text**. Start with a disposable field and confirm punctuation. If pairing/profile registration fails, check the phone/host Bluetooth service support and report the OS/model/error rather than weakening pairing security. Switch back to Network for receiver-acknowledged Unicode transfer.

## Limits and safe use

- Network mode injects OS input operations or uses the selected mobile input method. It is not a physical USB keyboard and cannot operate firmware/UEFI or all secure login/UAC/password surfaces. Your normal keyboard remains usable.
- Keep the intended field focused. Target autocorrection, smart punctuation, shortcuts or formatting can change received input. An acknowledgement confirms the input operation, not that the target app saved an identical document.
- Start with a disposable multiline sample containing repeated spaces; compare it exactly before sending important text. Do not use Return-delimited content in a shell/command prompt unless you intend those commands to execute.
- WPM uses five characters per word. Pauses, corrections, receiver work and network conditions add overhead. Displayed acknowledged-text rates are not SSH network-byte throughput or a guaranteed benchmark.
- Stop/Disarm cooperate with in-flight work. After a disconnect or uncertain acknowledgement, inspect the destination rather than resending automatically. Keep applications open and mobile devices foreground/unlocked as their platform requires.
- Optional app metrics are off by default and are separate from website analytics. Metrics, Help and named profile controls are included in 2.5.1, with event coverage documented per platform. No GitHub installation token is required.
