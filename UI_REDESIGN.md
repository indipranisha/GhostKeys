# Android receiver UI reviews — 2.2.1 / 2.2.2

The running regular Android receiver was the requested target. Mac receiver source in `ui.py` and pinned `ICON_SOURCES.json.receiver_lucide` supplied the visual reference. No Figma or new design service was required.

## Reused design elements

- Mac navy #1C3260, teal #087E74, page #F0F5F5 and pale actions #E8F1F1; red/green/gray status colors and violet About icon. Secondary copy is slightly darker (#617584) to reach approximately 4.79:1 contrast against white.
- Existing GhostKeys logo; Lucide paths from the exact same upstream revision as the Mac receiver, translated into Android vector drawables. No enlarged bitmap icons, icon fonts or icon-library runtime dependency.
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
- Final dialog cleanup and unchanged-state rendering cache passed the two targeted UI/account-dialog tests (3.136s), with a fresh successful build/Lint pass. Hosted [CI 47640119137](https://github.com/indipranisha/GhostKeys/actions/runs/47640119137) passed build, Lint, unit tests and API31/API36 device gates. Each hosted suite passed seven tests and skipped the two explicit opt-in physical/screenshot fixtures.
- No new runtime dependency or manifest permission. New vector assets include their exact pinned source/license. No CPU/RAM/battery benchmark or OEM longevity claim is made.

## Physical UI review installation

The exact normal-package CI release APK from implementation commit `d593c1821be9f1606351eb6955d306e6bf97cf3d` was owner-signed, verified non-debuggable and installed in place over regular 2.2.0 on the Samsung SM-M356B / Android17 phone. Non-signature entries, including provenance, match the CI APK. APK size 1,371,938 bytes (+21,568 bytes versus 2.2.0). No stable 2.2.1 release/tag was published.

- Existing SSH login/password verifier, token and Keystore host identity retained; the Mac sender authenticated using its existing Keychain entries and pinned host key. No password/token rotation was performed.
- Android reset the active input method to Samsung during the package update. GhostKeys was reselected before testing; this OS migration behavior is documented.
- The actual Mac sender transmit path passed Wi-Fi typing to a disposable editor: exact repeated spaces, Return, random pause intervals, and forced wrong-letter/backspace corrections. Arm/Disarm and heartbeat state passed. No personal notes were edited.
- A temporary owner-signed maintenance/test helper resumed the explicitly requested SSH service after the update; it was removed afterward. This helper is not in the repository or production APK, and adds no automatic server startup to the app.
- The regular receiver uses its configured LAN address / SSH8023 / Receiver8765 in this test setup. The Mac sender uses Local18765 to coexist with the independent Mac receiver. Private credentials are not logged or included in this document.

Remaining limits: no new OEM longevity, battery/CPU/RAM or sustained-throughput benchmark. Existing application light-theme behavior retained; this task does not introduce a dark theme.

## 2.2.2 requested refinements

Whole ovals are now ToggleButton-accessible controls, with no nested Android Switch widgets. Confirmed operation state drives their color. SSH Start/Stop is a single oval in the Built-in SSH heading row. Token reveal/copy/refresh/QR faces use 7.5% inset per edge (85% visible size), retaining 48dp tap targets; glyph sizing also uses 85%.

The QR is generated offline with ZXing core 3.5.4. Eight JVM tests pass, including QR encode/decode and exact five-key v1 schema checks. API35 full suite with snapshots: nine passed, one opt-in physical fixture skipped (24.406s). The QR UI test validates secure-window flag, decode of the displayed bitmap, no password, and bitmap cleanup. An initial test asserted cleanup before the asynchronous Android dismiss callback; waiting for the UI idle queue corrected the test timing.

About reuses Android Sender's logo/title/version layout, tagline, inline creator hyperlink, LinkedIn link, update status and exact action PNGs. Its buttons match the sender's pale, compact 4dp style and no longer stretch full width. All ten branches have the installed-role naming contract; platform display-name source metadata was audited, and existing desktop/iOS names were retained. Android Sender's compiled regular app label is GhostKeys Sender. Desktop launcher tests: three passed, Windows-only case skipped on macOS. Native Windows/iOS packages are not newly rebuilt for unchanged metadata.

Final 2.2.2 targeted UI/QR/snapshot rerun passed at the normal viewport (6.072s), and at 320dp with 130% font scaling (6.070s). Source application label audit passed for all ten role branches. Hosted/device validation follows the committed implementation.

## Final 2.2.2 validation and installation

- Receiver [CI 47657986293](https://github.com/indipranisha/GhostKeys/actions/runs/47657986293): build, Lint, eight unit tests and Android12/API31 plus Android16/API36 device gates passed. Hosted device suites each passed eight tests and skipped two opt-in physical/screenshot fixtures.
- Sender [CI 47657932530](https://github.com/indipranisha/GhostKeys/actions/runs/47657932530): build, Lint, ten unit tests and API31/35/36 device gates passed. The first API36 attempt failed before app testing while downloading the existing v1.3.0 negative-signature fixture (“release not found”). Only that job was rerun and passed; successful checks were reused.
- Interoperability: production receiver QR encoder → QR decoder → the actual compiled Android sender pairing parser passed. This verifies the exact legacy draft schema; a new physical camera scan on a second phone was not performed.
- Owner-signed, non-debuggable regular 2.2.2 Sender and Receiver APKs were installed in place on the Samsung Android17 phone. Exact non-signature APK contents, including provenance, match their successful CI builds. The temporary helper queried Android PackageManager and confirmed installed labels exactly “GhostKeys Sender” and “GhostKeys Receiver”.
- Existing receiver password, token and SSH host key remained valid: the Mac sender's real transmit function authenticated through Wi-Fi and passed exact spaces/Return, random pauses, forced corrections, Arm/Disarm and heartbeat checks in a disposable editor. No personal notes were edited. The receiver keyboard was reselected after the update.
- The temporary maintenance/test package was removed. The receiver's SSH foreground service remains running. The Mac sender process/editor was not restarted or edited; its Network control can reconnect after the update.
- Main app names were audited across all ten branches. Existing desktop/iOS names were retained, with no new native Windows/iOS build claims; their new commits document the shared naming contract. Intervening Linux remote documentation was preserved when syncing the changes.

These remain UI/naming review builds. Stable 2.2.0 and its tags/releases are unchanged; no stable 2.2.2 release was published.
