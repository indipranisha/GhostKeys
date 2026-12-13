# Feature and platform matrix

**Historical hardware evidence: iOS Sender and Receiver 2.5.1 passed the documented exact-text workflows on 11 December 2026. The 2.6.0 release preserves that logic; no fresh physical-device pass is implied.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

Shared behavior uses the same protocol where supported; operating-system restrictions are explicit.

| Capability | Windows | macOS | Linux | Android | iOS |
|---|---|---|---|---|---|
| Sender / Receiver branches | Both | Both | Both | Both | Both |
| Network sender through authenticated SSH | Yes | Yes | Yes | Yes | Yes, password authentication |
| Receiver text input | Desktop session | Accessibility-approved desktop | X11 desktop | Selected GhostKeys input method | Selected GhostKeys custom keyboard + HTTPS relay |
| SSH service for receiving | Windows OpenSSH | macOS Remote Login | OpenSSH server | Built in; no Termux | Runs on trusted Mac/Linux relay host |
| Bluetooth HID sender | — | — | — | Device/profile dependent | — |
| Character / Batch, 2–128 characters (default 16; legacy receivers negotiate 64) | Yes | Yes | Yes | Yes in Network mode | Yes in Network mode |
| 1–800 WPM, ms countdown/pauses, mistakes/correction | Yes | Yes | Yes | Yes | Yes |
| Start/Resume, Pause, Stop | Yes | Yes | Yes | Yes | Yes |
| Cut, Copy, Paste, Select all, Undo, Redo, Clear | Yes | Yes | Yes | Yes | Yes |
| Words / code points / literal spaces / sentence endings | Yes | Yes | Yes | Yes | Yes |
| Receiver token view/copy/rotation/QR | Yes | Yes | Yes | Yes | Relay-managed tokens; separate keyboard import |
| Sender QR camera import | Manual settings | Manual settings | Manual settings | Native Google scanner | Native iOS scanner when supported |
| Secret storage | Windows Credential Manager | Keychain | Secret Service | Android Keystore | Keychain; Receiver active relay token is memory-only; explicitly saved named profiles use device-only Keychain |
| Tray restore / Quit | Tray + Quit | Menu bar + Quit | Tray when supported + Quit | System lifecycle / app controls | App switcher / End session; no forced process exit |
| Public update check / About dot | Yes | Yes | Yes | Yes | Yes; signed installation remains required |
| Distribution | Online/source installer | Online PKG/source installer | Online/source installer | Signed APK | Registered-device development IPA + simulator/source |

The editor sentence count is punctuation-based: groups ending in `. ! ? 。 ！ ？` followed by whitespace/end. It is a useful live counter, not a linguistic sentence parser. Character counts are Unicode code points. Display counters do not change transmission cursors or rewrite pasted text.

Rates are based on receiver-acknowledged text, never SSH/TCP overhead. Desktop sender/receiver and Android Receiver show B/s, char/s, words/s, char/min and words/min; mobile Senders show the same units. iOS Receiver exposes acknowledgement counters through its keyboard protocol; its companion app cannot read another process’s live keyboard state. Do not treat a foreground relay setup check as a live typing connection.

Humanise values remain active but read-only in Batch mode; switch to Character to edit them. Batch pacing happens at the receiver. Stop/Disarm cancel active work; an ambiguous acknowledgement never causes automatic replay. Receiver arming ends on manual Disarm or process exit, and input still requires a valid focused target. Disconnect and arming are separate states.

QR v1 contains only IPv4, SSH username and receiver token. It contains no password, private key or port. Match the SSH/Receiver ports manually after scanning. A QR is a secret because it contains the receiver token. Desktop Senders retain manual connection entry; no camera requirement is introduced.

USB-C/USB-B describe connectors, not HID capability. A normal laptop-to-laptop USB cable does not make this software a USB keyboard. No USB HID mode is shipped. See [known issues](KNOWN_ISSUES.md).

Bluetooth metrics describe locally submitted HID reports, not receiver-confirmed target text. Network acknowledgements confirm receiver input operations, not that the target application saved its document.

## iOS hardware-validation coverage

Both installed iOS 2.5.1 apps were **hardware-tested within the following historical scope** on one iPhone 16 Pro reporting iOS 27.2.1:

| Role | Exact received text | Tested path |
| --- | --- | --- |
| iOS Sender | Character: 116 characters; Batch size 128: 153 characters | Installed Sender GUI → pinned Mac SSH over the USB developer IP network → installed Mac Receiver → native macOS text field |
| iOS Receiver | Character: 51 characters; Batch size 8: 27 additional / 78 cumulative | Installed Mac Sender engine → temporary restricted SSH fixture and relay → Wi-Fi HTTPS → actual iPhone keyboard preview |

Receiver Batch pause/resume, mistake correction, random pauses and disarmed rejection passed. Expected/received text, byte counts and hashes are in [the validation report](IOS_HARDWARE_VALIDATION_2.5.1.md). Temporary certificate trust, credentials, services and test helpers were removed, and the original Sender preferences restored.

This is not certification of all controls, third-party target apps, iPhone/iPad models or iOS versions. Physical QR-camera capture, accessibility/font scaling, long background/reconnect/soak testing, resource/battery profiling and update/rollback acceptance were not covered. Active Stop and stale-session replay rejection were not newly exercised in this run; the Mac Sender GUI Start button was not used for the Receiver direction. There was no new Cloudflare benchmark. Development IPAs remain registered-device, expiring builds; the Receiver still requires a trusted HTTPS relay, its selected custom keyboard and Full Access. The USB developer IP path was network transport, not USB HID. Other platforms' test status is unchanged.
