# Controls, profiles and diagnostics — local candidate

These changes are unpublished. The coordinated GitHub release is held until cross-platform testing is complete. The visible application version has not been advanced; do not confuse this local candidate with the existing published build.

## Typing controls

Sender Batch accepts 2–128 characters and defaults to 16 for a new configuration. Existing saved sizes remain unchanged. Character mode is retained. Timing and Humanise retain their existing behavior; the receiver paces one acknowledged in-flight batch and applies the saved pauses and corrected mistakes. Editing Humanise values remains disabled where Batch previously disabled it. The new batch_128_v1 feature advertises the expanded limit. A sender using an older humanised_batch_v2 receiver sends chunks no larger than 64. The legacy synchronous batch path retains its existing boundary. Never automatically replay a batch after an uncertain acknowledgement.

Up/down controls increment numeric preferences without changing the form's allocation. Invalid typed values are still rejected by validation. Random Pause, Introduce Typing Mistakes, credential visibility and privacy preferences use labeled sliders with explicit enabled/disabled states. Command controls remain confirmed-state ovals rather than speculative preference switches. The pause-off summary stays on one line.

## Named connection profiles

A profile has an alias and destination settings. It is not an OS account. Use a unique alias of 1–60 printable characters; up to 50 saved profiles are supported. Save profile persists the named draft. Selecting a profile fills a draft; it does not silently reconnect or replay text. Delete removes the saved profile and its app-owned secrets, never an operating-system account. Preserve editor text before changing destinations.

Desktop: Settings → Profiles → choose or New → edit Connection and Protected secrets → Save profile. Use draft returns edited values to Settings; the outer Save applies them. Escape/Cancel leaves the active connection unchanged. Secrets use the OS credential store, with no plaintext fallback. The metadata file is private to the local user. On Linux, unlock a functioning Secret Service backend; on macOS use Keychain and on Windows use the supported system credential store. If unavailable, saving protected profiles fails with a storage code. The existing receiver token file remains private and supported.

Android Sender: Settings → Connection profiles. Choose a saved alias or New, edit the draft, and Save profile. Choose returns it to Settings; Settings Save applies it. Use current settings refreshes an existing profile draft before saving it under the selected alias. Profiles are encrypted with AES-GCM using Android Keystore. They are separate from legacy automatic destination credential caching.

Android Receiver: configure its embedded SSH account first. In Settings → Connection profiles, save or choose an alias. Choose prompts for explicit Apply. Applying requires SSH and the receiver listener stopped, receiver disarmed and sender disconnected. Saved SSH passwords remain salted verifiers; they cannot be displayed as plaintext. To change a password, update it in SSH account settings, use current settings in the profile editor and Save profile. A retrievable receiver token can be revealed. Host keys are not replaced by switching a profile.

iOS: Settings → Named connection profiles. Selecting an alias changes that settings draft. Save profile writes the named entry to device-only Keychain; the outer Settings Save applies it. iOS Sender profiles include the destination and pinned SSH key. iOS Receiver profiles contain its HTTPS relay URL and token; they do not turn iOS into an SSH server or bypass keyboard Full Access. Copy relay settings into GhostKeys Keyboard using the existing protected, expiring clipboard flow.

## Shortcuts and help

See [Shortcuts](SHORTCUTS.md). Desktop application bindings precede widget defaults to prevent double Undo and unintended Ctrl+K edits. Clipboard shortcuts use the focused editable field. Modal settings block main-window actions. Help is available on desktop's ? button and in mobile Settings. Search bundled workflows and diagnostic codes without Internet access. Escape cancels the front dialog; in the main desktop Sender it stops playback.

## Metrics

[googleanaytics.md](googleanaytics.md) describes the opt-in client and protected collector. Ten verified reporting streams exist. The protected collector and all ten routes are now verified; local candidates send only after an explicit opt-in Save. Existing released apps are unchanged, and GitHub publication remains on hold. A public Measurement ID is not a private API secret. No API secret is packaged in any app. Offline metrics failures are dropped and do not affect typing.

## Validation and release gate

Unit, protocol, build and desktop UI-fixture checks are separate from physical cross-platform acceptance. Read CROSS_PLATFORM_VALIDATION.md for executed results and remaining gates. No tag, version advancement or release is authorized until those gates are complete and the coordinated publication is approved.
