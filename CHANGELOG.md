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

# 2.1.1

- Add linked creator attribution and installation, usage, known-issue and documentation index guides.
- Keep mobile candidates separate from validated stable desktop packages.

# Changelog

## 2.1.0 — Release candidate (unpublished)

- Restore the Android 12 / API 31 minimum for the full-platform release candidate; keep target/compile API 36.
- Remove the Android sender About screen's test-only Previous versions dropdown and its unused release-history fetch.
- Match Network connect/disconnect glyphs to the Mac receiver using fresh Lucide plug/unplug vectors; retain existing status logic and colors.

- Add Android SSH pairing QR import, token-free public updates, compact connection controls, acknowledged transfer rates, and an 800 WPM limit.
- Add optional Bluetooth HID beta for explicitly paired devices, with foreground-only safety and unsupported-character rejection.
- Fix a background-thread window update and keep Settings Save visible on narrow displays.
- Passing emulator source gate covers API 31, 35, and 36; physical Bluetooth and production signing remain release gates.

## 2.0.1 — Android Sender redesign

- Ensure Stop completes the existing Sender state reset inside non-cancellable cleanup, avoiding a stuck sending state after coroutine cancellation.
- Advance Android to versionName 2.0.1/versionCode 2000001 for an in-app upgrade from the production-signed 2.0.0 APK.
- Retain the previous compressed DEX packaging explicitly so the API 31 floor does not inflate APK downloads; keep native library packaging unchanged.
- Require Android 12+ (minSdk 31) in the app and upgrade harness; future native CI targets 31/35/36 only. Remove obsolete pre-28 package-signature branches while preserving the same supported-platform checks, and merge the equivalent pre-31 navigation style.
- Add rounded bordered cards, equal state chips and connection controls, an attached accessible outline-icon editor toolbar/count footer, compact timing inputs and selectable Timing/Humanise views. Preserve callbacks, saved preferences, protocol, secure credential storage and playback.
- Reflect updated numeric preferences without overwriting incomplete edits.
- Cache text counts between transfer-only updates; retain 48dp hit targets and allow large-text reflow. Make small contrast corrections to the requested teal/grey values.
- Add the owner-supplied developer LinkedIn HTTPS link and graceful unavailable/policy handling in About.
- Add focused UI, intent, network/lifecycle/typing and supported-OS QA coverage. See REDESIGN_QA.md for executed results and remaining measurement limits.

## 2.0.0 — Stable

- Clear stale text-field focus before opening Settings/About or switching preference tabs; make installer acceptance own its foreground activity.
- Update bundled Bouncy Castle from 1.83 to 1.85.2 to address published component advisories.
- Align all six roles at 2.0.0. Desktop security updates require Python 3.11+, Pillow 13 and modern Paramiko 5.1 SSH signatures; Android API 26 support, wire protocol, app ID, signing identity and saved profile format are unchanged.
- Verify the exact final source commit and a real signed production 1.3.1 → 2.0.0 package upgrade before stable publication.
- Include RELEASE_WORKFLOW.md, migration guidance and exact release/audit evidence.

- Use dark system navigation controls on a light background in the app and its dialogs.
- Reduce the requested action text by 20% and icon height by 25%, with 2% horizontal padding per side and content-sized visible buttons.
- Reduce Timing/Humanise text by 20% and keep their 6dp corners; tabs remain text-only.
- Use 33.6dp minimum input frames (40% below 56dp) for Humanise and Settings, with external labels and room to grow for accessibility fonts.
- Reduce the gap between the two Humanise option rows by 70% and Remember secrets text by 40%.
- Verified the refined controls, editable compact inputs and system-navigation contrast on Android 8, 15 and 16: five unit tests and eight native checks per emulator passed ([CI](https://github.com/indipranisha/GhostKeys/actions/runs/46589844778)).

- Keep compact Connect, Arm, Disarm and Disconnect actions in one row on Android.
- Reduce clipboard button padding, labels and icon sizes while retaining Android touch targets.
- Check narrow-phone toolbar alignment, unclipped labels and all six editing actions in native UI tests.
- Previous compact-toolbar verification: Android 8, 15 and 16, five unit tests and eight native checks per emulator passed ([CI](https://github.com/indipranisha/GhostKeys/actions/runs/46498165752)).

## 1.3.1

- Preserve the Remember secrets choice, including migration of memory-only 1.3.0 profiles.
- Save valid typing preferences independently of encrypted credentials.
- Retain connection settings when remembered credentials cannot be decrypted.
- Add native update download/signature/installer checks and a separate signed-upgrade test harness.


## 1.3.0

- Introduce native Android sender in its own branch with packaged SSH/crypto libraries and Linux-inspired GhostKeys UI.
- Support desktop receiver protocol, corrected typing, independent random pauses, pause/resume, live text counts/highlights and transfer status.
- Keep long pasted text inside a bounded, scrollable editor so controls stay reachable.
- Preserve Android system splash and add centered logo zoom/fade transition.
- Check private GitHub releases automatically, show About update dot, validate APK identity and use the system installer.

## Unreleased — cross-platform humanised batches

- Added explicit Character/Batch mode and 2–64 character jobs to senders.
- Receivers pace jobs locally with randomized pauses and corrected mistakes; stop/disarm/focus/session safeguards retained.
- Humanise becomes read-only in Batch mode without discarding its values.
- iOS roles compile only and remain hardware untested; no stable release is asserted.
