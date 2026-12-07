# 2.1.2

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
