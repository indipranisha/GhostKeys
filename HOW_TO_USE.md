# How to use GhostKeys Receiver on Windows

[Complete instructions](INSTRUCTIONS.md) · [Install and grant permissions](HOW_TO_INSTALL.md) · [All ten builds](BUILD_GUIDE.md)

## Receive text step by step

1. Start this Receiver in the target user's supported desktop/session or select its mobile keyboard as described above. Verify SSH availability (the relay host for iOS).
2. Obtain the current IPv4, actual SSH/Receiver ports, SSH account and private Receiver token. For iOS use the separate relay **sender token** for the Sender; the phone/keyboard uses its keyboard token.
3. Share the token or supported Network pairing QR privately. A QR is not a passwordless login: the Sender still needs its SSH authentication separately. Desktop/Android token Refresh invalidates old tokens; stop active sends and reconnect with the new token. iOS relay rotation is managed on the relay host.
4. Configure and Save the Sender. Confirm its host key before trusting the connection. A Receiver accepts a Sender connection; its Network control disconnects a current peer rather than initiating a connection.
5. Open a blank disposable target field and arm using the Receiver oval or the connected Sender's control. Verify actual availability; app/keyboard permission and target focus are still required.
6. Send a short multiline sample with repeated spaces. Compare it exactly. Watch the Receiver/keyboard status and acknowledged statistics where the platform exposes them. Sender device/OS/version is reported metadata, not an independently verified identity.
7. Pause/Stop from the Sender or Disarm to interrupt input. End with Disarm and Disconnect; explicitly stop Android's SSH service if it should no longer listen. Arming is not an SSH connection and can remain armed while no Sender is connected, until manual Disarm/process exit or an explicitly configured supported idle policy.

For iOS, keep GhostKeys Keyboard selected and visible. Switching keyboards/leaving the field can end the typing session. If the extension is recreated, reimport its relay settings. For desktop receivers, minimize only when a working tray/menu-bar Restore action is available; otherwise use the taskbar/Dock/app shortcut.

## Limits and safe use

- Network mode injects OS input operations or uses the selected mobile input method. It is not a physical USB keyboard and cannot operate firmware/UEFI or all secure login/UAC/password surfaces. Your normal keyboard remains usable.
- Keep the intended field focused. Target autocorrection, smart punctuation, shortcuts or formatting can change received input. An acknowledgement confirms the input operation, not that the target app saved an identical document.
- Start with a disposable multiline sample containing repeated spaces; compare it exactly before sending important text. Do not use Return-delimited content in a shell/command prompt unless you intend those commands to execute.
- WPM uses five characters per word. Pauses, corrections, receiver work and network conditions add overhead. Displayed acknowledged-text rates are not SSH network-byte throughput or a guaranteed benchmark.
- Stop/Disarm cooperate with in-flight work. After a disconnect or uncertain acknowledgement, inspect the destination rather than resending automatically. Keep applications open and mobile devices foreground/unlocked as their platform requires.
- Optional app metrics are off by default and are separate from website analytics. Metrics, Help and named profile controls are included in 2.5.0, with event coverage documented per platform. No GitHub installation token is required.
