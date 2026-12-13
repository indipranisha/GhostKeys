# 2.1.2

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

- Consolidate to ten canonical platform-role branches; preserve old branch tips as tags.
- Add installation download links and desktop setup launchers.
- Fix desktop update discovery from historical local branch names while preserving role validation.
- Align source version metadata; mobile packages remain test candidates.

# 2.1.1 — mobile test updates

- Schedule SSH channel creation on the network event loop with a bounded timeout.
- Report Keychain save failures and preserve active settings when a draft is rejected.
- Preserve a valid zero countdown across reload.
- Add two simulator settings/credential regression tests and a tested simulator installer.

- Add linked creator attribution and installation, usage, known-issue and documentation index guides.
- Keep mobile candidates separate from validated stable desktop packages.

# Changelog

## 2.1.0 — iOS sender development candidate (unpublished)

- Add an iPhone/iPad sender with native SwiftUI compose, connection, status, timing, Humanise, settings and About views.
- Use SSH with password authentication, explicit host public-key pinning, bearer-token receiver requests and device-only Keychain storage for secrets.
- Add send, pause/resume, stop, remote arm/disarm and receiver heartbeat status.
- Keep the receiver lease alive during long countdowns and pauses; complete each SSH reply once if a channel times out or fails.
- Fix initial simulator letterboxing with a generated launch screen. See TEST_REPORT.md for verified results and open release gates.

The public stable release remains 2.0.1 until this candidate and the other platforms pass RELEASE_WORKFLOW.md.

## Unreleased — cross-platform humanised batches

- Added explicit Character/Batch mode and 2–64 character jobs to senders.
- Receivers pace jobs locally with randomized pauses and corrected mistakes; stop/disarm/focus/session safeguards retained.
- Humanise becomes read-only in Batch mode without discarding its values.
- iOS roles compile only and remain hardware untested; no stable release is asserted.
