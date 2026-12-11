# Historical candidate validation preceding 2.5.0

> Historical report. **Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.


This is the dated pre-release evidence snapshot, retained without relabeling its tests. The 2.5.0 release notes and attached CI/local/package verification supersede its publication HOLD status. Physical-device limitations remain explicit.

# Cross-platform validation — unpublished candidate

Updated: 10 December 2026. Version metadata remains **2.4.0**. These local changes differ from the published 2.4.0 build. No source commit, GitHub push, version advancement, tag or stable release was created. Three existing upstream commits were fast-forwarded into their local checkouts without discarding work. Installer snapshots have their own local-only Git history for updating; they are not published release commits.

## Current result

**Available checks PASS; coordinated release HOLD.** Code/packaging findings from the parity audit are fixed. Full native and physical end-to-end acceptance remains incomplete. See [fixes, installation formats and platform differences](PARITY_FIXES_AND_TESTING.md).

## Executed desktop checks after the final desktop changes

| Role | Result | Scope |
|---|---|---|
| sender-macos | 134 passed; 3 skipped (137 discovered) | Full local desktop suite on macOS |
| receiver-macos | 125 passed; 6 skipped (131 discovered) | Full local desktop suite on macOS |
| sender-linux | 79 passed; 2 skipped (81 discovered) | Portable/UI fixture checks on macOS; not native OS acceptance |
| receiver-linux | 57 passed; 1 skipped (58 discovered) | Portable/UI fixture checks on macOS; not native OS acceptance |
| sender-windows | 79 passed; 2 skipped (81 discovered) | Portable/UI fixture checks on macOS; not native OS acceptance |
| receiver-windows | 57 passed; 1 skipped (58 discovered) | Portable/UI fixture checks on macOS; not native OS acceptance |

The suites cover isolated installed-entry imports from all six actual installer manifests, profile storage/draft semantics, Help, metrics consent/redaction, role shortcuts, controls, tray fixtures, batch negotiation and relevant protocol behavior. Nested updater guide/metadata installation, rollback, symlink rejection and missing-runtime-module rejection passed. Candidate archive exclusion and fresh local Git snapshot checks passed. Mac splash tests verified a clear non-opaque native panel, no shadow/border, animation completion and main-window restoration. Native Linux/X11-only checks and role-inapplicable checks remain explicitly skipped. Mac fixtures do not establish full interactive tray, all-shortcut, scaling or real protected-store acceptance.

## Android checks

| Role | Result | Scope |
|---|---|---|
| sender-android | 21 unit tests; **18/18** final API 35 emulator tests; Lint, debug and unsigned release build passed | Full SSH/trust/forwarding integration against a disposable Mac fixture, UI/editor/settings/About, preferences, update checksum/package/version/signature rejection and native installer confirmation, profile encryption/tamper/default-off metrics. New narrow-header test validates no text overflow at 320dp and double font scale. |
| receiver-android | 14 unit tests; **13 unique emulator cases passed**; Lint, debug and unsigned release build passed | Ordinary run: 11 passed and 2 opt-in cases skipped. Both opt-in cases then ran successfully: UI snapshots and external SSH handshake. Includes selected IME exact text/correction/focus, 128-code-point humanised batches, service stop/restart, authentication/token/forwarding restrictions, QR pairing, profiles and settings. |

Android min SDK 31/target SDK 36 is verified from APK metadata. API 35 is the emulator used in this pass; API 31/32/33/34/36 and physical-phone acceptance were not repeated. Preview package IDs, labels, signatures and production unsigned package IDs are verified separately; preview builds cannot replace a stable signing identity. Sender and Receiver use different existing preview Gradle flags, and this was checked before preparing downloads.

The final Sender SSH fixture captured exactly two expected sessions, including correction backspace, repeated spaces, Return, emoji and pause/resume text. These are real Android emulator/SSH/protocol operations with a recording backend, **not live macOS keystrokes or a Cloudflare performance benchmark**. The separate external Mac SSH client pinned the emulator Receiver's reported host key, authenticated, forwarded to its allowed loopback receiver port, observed connect/heartbeat/disconnect and confirmed forwarding to another port was administratively denied. It sent no keystrokes and is not a physical Wi-Fi test.

Representative 320dp Sender and Receiver screenshots were captured and reviewed. The original Sender mid-word brand wrap was fixed; the revised header retains full-size action touch targets and uses a second row on narrow/scaled layouts. Normal wider layouts retain the single header row. Receiver main/Settings/About are scrollable/readable in the narrow fixture; this is not an exhaustive visual audit at every supported density.

## iOS checks

- Sender simulator: 13 XCTest tests passed, including protected profile persistence, editing/clipboard, pairing, batch boundaries, diagnostics and stable-update selection.
- Connected iPhone Sender: 13 tests discovered, **10 passed and 3 intentionally simulator-only credential/profile fixtures skipped**. Editor tests use an isolated app window and restore the clipboard. No live end-to-end typing result is inferred.
- Receiver: 7 Python relay/transport tests passed; simulator app and keyboard extension built. The unchanged Swift protocol's earlier 128/129/cancel/lease checks remain applicable and were reused rather than relabeled as new executions.
- Both Release device builds signed successfully. Both development IPAs passed deep/strict code-sign verification, including after IPA extraction. Embedded profiles are valid for the registered iPhone only, were renewed on **10 December 2026** with Apple-issued seven-day profiles. Sender expires **17 December 2026 at 16:36:37 IST**; Receiver/keyboard effective expiry is **17 December 2026 at 16:37:32 IST**. Actual UTC/IST values and all extension profiles are recorded with the renewed artifacts. No unlimited development validity is supported by this Personal Team.
- Signed Receiver installed and launched on the connected iPhone. Full physical Sender/Receiver relay-to-keyboard exact-text, Humanise/Batch, interruption and lifecycle acceptance is still pending. Neither iOS role is marked fully hardware-validated or release-ready.

No temporary HTTPS trust certificate was created and no Mac double-space punctuation preference was changed in this pass.

## Security, stability and resource scope

Authentication, strict host-key checks, loopback forwarding allowlists, bearer tokens, protected credential storage, draft Save/Cancel semantics, typing focus guards, ordering, cancellation and no automatic replay after uncertain acknowledgements remain intact in completed regression checks. Coded diagnostics exclude raw private errors. No production credential, typed user text, clipboard, endpoint or private Google key is packaged as an Analytics event. Consent stays off by default; offline failures remain silent and bounded. Android throttling is shared across metrics instances.

A complete vulnerability audit, prolonged soak test, full CPU/RAM/battery profile and new LAN/Cloudflare benchmark were not performed. APK/installer sizes and SHA-256 values are recorded, without claiming application-wide performance improvement. No Cloudflare configuration was changed. Existing working Mac applications were not replaced; available iPhone checks installed/tested their signed candidate apps.

## Analytics and hosted Help — reused verified evidence

The prior ten-route strict Google validation and Realtime processing checks, protected server-key storage, collector bounds/redirect rules, website privacy notice and hosted Help remain applicable: the collector, hosting keys and streams were not changed in this pass. Existing website property/stream/timezone/currency remain preserved. All ten candidate roles retain their own role tag. Lifecycle event coverage is explicitly documented per platform in [googleanaytics.md](googleanaytics.md); an event allowlist does not promise every role emits every event, nor lossless delivery.

## Installer preparation

Six desktop role-specific source installer ZIPs and two unsigned Mac setup PKGs bundle the actual candidate code. The Mac setup launcher persists a user-owned source snapshot; extracted Windows/Linux source must be retained for updates. Public GitHub update sources require no GitHub installation token. These desktop installers still need the documented OS prerequisites and internet dependencies. No signed Windows MSI/EXE, notarized offline Mac app or universally installable iOS package is claimed.

Android debug-signed preview APKs are separate test applications; production release APKs remain unsigned until the original production key is available. iOS packages include registered-device development IPAs and simulator ZIPs. The candidate artifact directory includes role/package/signing checks, checksums and BUILD_MANIFEST.json. Public updater checks do not offer these unpublished same-version candidates; install them manually for acceptance.

## Release gates still open

1. Native Linux and Windows clean-install/upgrade, OS credential store, permissions/backend, UI/shortcut and tray acceptance. The known Debian SSH address was unreachable from this Mac during this pass; no Windows test host was available.
2. Physical Android and full physical iPhone end-to-end exact typing, Humanise/Batch pause/resume, Stop, Disarm, disconnect/reconnect, persistence and update acceptance. Limited iPhone tests and emulator tests do not close this gate.
3. Complete installed Mac acceptance at supported scaling and all shortcut/protected-store/tray interactions, plus real LAN/Cloudflare retest and relevant resource profiling.
4. Production signing and the coordinated version/release decision; then commit/push applicable branches, Wiki/docs and final installers, run remote CI and publish together. **No GitHub release is published here.**
