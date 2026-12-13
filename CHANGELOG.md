# 2.2.2 — Android UI / naming review build (not a stable release)

## 2.6.0 — 13 December 2026

- Add separately installable Python CLI Sender and Receiver branches for Windows, macOS and Linux.
- Synchronize all twelve role branches to version 2.6.0; existing GUI behavior and artwork are preserved.
- See RELEASE_2.6.0.md for installation, security and validation limits.

## 2.5.1 — 2026-12-11

Approved 4 px blue/red role icons and native derivatives; approved grey shared project mark and documentation/website media derivatives. Corrected stale publication guidance and synchronized release metadata/installers. Existing transport/security behavior unchanged. See [release notes](RELEASE_2.5.1.md).


## 2.5.0 — 2026-12-10

Coordinated profiles, labeled controls, Help/diagnostics, optional metrics, batch 2–128/default 16, receiver-paced humanisation, desktop UI/tray/update fixes, iOS QR/draft/host-key fixes, and approved role app icons. Shared project branding remains unchanged. See [release notes](RELEASE_2.5.0.md) and attached validation records for measured coverage and distribution limits.


## Unreleased — cross-platform parity follow-up

Fix desktop installer/runtime payload omissions, nested Help updates and rollback safety; align shared desktop UI/icons/transparent Mac splash and receiver dialogs/shortcuts; standardize batch/profile documentation; complete acknowledged metrics hooks and redacted diagnostics; update Android instrumentation fixtures/assertions. Prepare local-source candidate installers and development test packages. Version advancement and GitHub release remain held for platform acceptance.

## Unreleased — labeled controls and named profiles

Labeled sliders, numeric steppers, 2–128 character batches (default 16) with legacy negotiation, protected named profiles, desktop shortcuts, coded diagnostics, offline help and opt-in metrics groundwork. Live metrics deployment and cross-platform physical acceptance remain pending. No release or version bump.


## 2.4.0

Standardized desktop editing/counts/rates and branding, iOS About/update/Receiver UI, Android Receiver telemetry, fresh Windows setup caches, and current cross-platform guides/Wiki. See RELEASE_2.4.0.md.

## 2.3.1

QR IPv4 discovery and manual override, Android explicit credential confirmation, safe Debian updates with local edits, and tested iOS keyboard dismissal. Unaffected roles receive coordinated version metadata. See RELEASE_2.3.1.md.

## 2.3.0

Synchronized platform versions; receiver-paced humanised batching, 2–64 character jobs, retained settings and cancellation safeguards. See [release details](RELEASE_2.3.0.md). iOS builds remain hardware-untested.

- Make the full connection/arming ovals the controls, with no nested switches; replace SSH Start/Stop buttons with one oval beside Built-in SSH.
- Add offline private pairing QR in the exact existing v1 sender schema: IP, SSH username and token only. The password is never encoded; ports remain manual.
- Reduce token action faces by exactly 15% and glyphs to 85% of the intended size while preserving 48dp hit targets.
- Match Android Sender About structure and action assets; creator attribution is a hyperlink, not a button.
- Confirm role-specific installed app names across all ten canonical branches; Android Sender's regular label becomes GhostKeys Sender.

# 2.2.1 — Android receiver UI review build (not yet a stable release)

- Reuse Mac receiver navy/teal palette, pale action buttons, 4dp button corners, logo and the same pinned Lucide icon family as crisp Android vector drawables.
- Compact Settings/About/Quit header, confirmed-state status controls, icon-only token reveal/copy/refresh and consolidated connection statistics.
- Move account, receiver-port, fingerprint and keyboard setup actions into Settings; keep Start/Stop SSH on the main screen.
- Refresh About and account styling; singleton dialogs, native tooltips, 48dp actions, responsive narrow/large-font layouts and sensitive-token clipboard metadata.
- Preserve SSH/keyboard/protocol/credential behavior. No new runtime dependency, permission or automatic server startup.

# 2.2.0 — Android receiver stable

- Promote the verified embedded SSH functionality into the regular owner-signed receiver; Termux is no longer required.
- Publish the stable regular APK with update discovery for older regular receivers and a migration guide for Preview users.
- Add a restricted embedded SSH server with app-specific username/password settings, persistent Android Keystore host identity and salted password verifiers.
- Add explicit Start/Stop and a visible foreground notification; no automatic boot/process-death restart.
- Allow only token-protected GhostKeys loopback forwarding; reject terminal, command, file-transfer and other forwarding channels.
- Keep the loopback API alive while SSH runs, without granting keyboard access or arming automatically.
- Add an optional isolated Preview package, retaining the existing receiver.
- Expand authentication, host-trust, forwarding, keyboard, foreground lifecycle and settings regression coverage.

# 2.1.2

- Consolidate to ten canonical platform-role branches; preserve old branch tips as tags.
- Add installation download links and desktop setup launchers.
- Fix desktop update discovery from historical local branch names while preserving role validation.
- Align source version metadata; mobile packages remain test candidates.

# 2.1.1

- Add linked creator attribution and installation, usage, known-issue and documentation index guides.
- Keep mobile candidates separate from validated stable desktop packages.

# Changelog

## 2.1.0 — Android receiver development candidate

- Added an Android 12+ user-enabled keyboard receiver with a loopback-only HTTP listener for an external SSH forward.
- Added private token generation and rotation, manual persistent arming, one-sender connection lease, focused-field typing, Space and Return key events, corrected-key acknowledgement and transfer counters.
- Added receiver controls for keyboard selection, token copy and visibility, and configurable local port.
- Debug compilation and Android lint pass. End-to-end device and signed release gates remain open.

## Unreleased — cross-platform humanised batches

- Added explicit Character/Batch mode and 2–64 character jobs to senders.
- Receivers pace jobs locally with randomized pauses and corrected mistakes; stop/disarm/focus/session safeguards retained.
- Humanise becomes read-only in Batch mode without discarding its values.
- iOS roles compile only and remain hardware untested; no stable release is asserted.
