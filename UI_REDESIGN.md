# Android receiver UI refresh — 2.2.1 review build

The running regular Android receiver was the requested target. Mac receiver source in `ui.py` and pinned `ICON_SOURCES.json.receiver_lucide` supplied the visual reference. No Figma or new design service was required.

## Reused design elements

- Mac navy #1C3260, teal #087E74, page #F0F5F5 and pale actions #E8F1F1; red/green/gray status colors and violet About icon. Secondary copy is slightly darker (#617584) to reach approximately 4.79:1 contrast against white.
- Existing GhostKeys logo; Lucide paths from the exact same upstream revision as the Mac receiver, translated into Android vector drawables. No enlarged bitmap icons, icon fonts or new runtime dependency.
- Settings/About/Quit icon header; 4dp buttons, compact status capsules and masked token row with eye/copy/refresh icons. Native Android switch indicators follow confirmed state only.
- White cards with a light border and modest corners; native dialogs/scrolling, input keyboards, ripples and tooltips. Status controls stack on narrow screens and larger fonts. Icon actions retain 48dp targets.

## Screen organization

Main: connection/arming controls, private receiver token, SSH Start/Stop, connection parameters and acknowledged transfer stats. Header Settings contains SSH account access, Receiver Port, copy host fingerprint, Enable/Choose keyboard. Settings and About are singleton windows. Closing/backgrounding hides the token. Quit disconnects/disarms, stops SSH and closes the receiver task; it does not silently change Android's selected input method.

The SSH password verifier, Android Keystore host identity, token protocol, forwarding restrictions, typing logic and persisted settings are unchanged. Saving receiver port retains the existing requirement to stop the listener first. The server still requires explicit Start after an app update/process death.

## Validation and distribution

This is a UI review build, not a published stable release. Stable 2.2.0 remains available. Source, build and emulator evidence are updated as verification completes. Full physical-device testing must be reported separately; do not infer manufacturer/OEM longevity or battery certification from emulator results. UI changes require fresh layout/lifecycle tests; prior protocol/security evidence is supplemented by the current regression suite.

## Captured review screens

[Receiver](docs/ui/receiver-main.png) · [Settings](docs/ui/receiver-settings.png) · [About](docs/ui/receiver-about.png). Captures are from the disposable API35 emulator, not a user's phone. Token stays masked.

## Executed local checks

- Java17 / SDK36: six JVM tests, Android Lint, debug/release APK and instrumentation APK builds passed.
- API35 full suite with optional screenshots enabled: eight passed, one opt-in physical fixture skipped (26.311s initial, 22.414s after layout adjustment).
- 320dp viewport / font scale1.3: two UI/snapshot tests passed (3.633s); default and narrow main, settings and About captures reviewed. Normal scale and viewport were restored.
- UI actions verify 48dp icon targets/tooltips, singleton About/Settings, account fields off dashboard, actual Arm/Disarm state and Quit. Credential dialog Cancel still preserves saved settings and has empty masked password drafts.
- Final dialog cleanup and unchanged-state rendering cache passed the two targeted UI/account-dialog tests (3.136s), with a fresh successful build/Lint pass. Hosted API31/36 gates and physical installation results will be recorded once completed.
- No new runtime dependency or manifest permission. New vector assets include their exact pinned source/license. No CPU/RAM/battery benchmark or OEM longevity claim is made.
