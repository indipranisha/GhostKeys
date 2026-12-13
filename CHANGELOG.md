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

## 2.1.0 — macOS receiver desktop release

- Add focus-guarded typing, masked token, pairing QR, reported sender details, and optional idle auto-disarm.
- Update role-specific installation guidance and dependency notices.
- Read the published role branch through an isolated checkout so About updates work when the installation source is on a work branch; refuse downgrades to an older published version.
- Refresh the Mac About tagline to the current GhostKeys wording.
- Replace the Mac receiver's separate action buttons with Network and Receiver status ovals, remove Emergency stop, add QR and eye icons, and show the version in its header.
- Replace receiver action icons with freshly rendered Lucide artwork, match the Android sender's Network plug/unplug symbols, and smooth status-oval backgrounds.

## 2.0.1 — Desktop update discovery

- Check stable tags for the installed role so Android releases do not trigger a desktop update notification.

## 2.0.0 — Stable

- **Breaking requirement:** desktop roles now require Python 3.11+ with Tk so installers can use patched Pillow 13. Python 3.10 installations must upgrade their interpreter and recreate only the app virtual environment before updating.
- Pin patched pip, setuptools and certifi for the private update environment; remove advisories inherited from older Python bootstrap tooling.
- Require Pillow 13 and Paramiko 5.1+ for current dependency security fixes; legacy RSA/SHA-1-only SSH servers must be upgraded. Existing configuration/credential-store identities and the receiver wire protocol are preserved.
- Reject unsupported Python before an in-app update changes files; installers reject an old virtual environment before copying application files.
- Validate both the Python 3.11 support floor and Python 3.13 with the native role suites and dependency checks.
- Align all six role versions and publish the Android compact controls, shorter fields and navigation-contrast fixes with patched Bouncy Castle.
- Include the shared RELEASE_WORKFLOW.md and current installation, permission, migration and release-evidence documentation.

## 1.3.1

- Keep the confirmed update dot during offline retry failures; clear it only after a successful current-version check.
- Refresh role installation, permission and troubleshooting documentation and native acceptance evidence.


Versions use Semantic Versioning. Before 1.0, a minor release may change the network protocol; upgrade both endpoints together.

## 1.3.0

- Add non-blocking stable-release checks and an About update dot to every desktop role.
- Add transparent borderless two-second logo launch with native fade and X11 compositor fallback.
- Support the separately packaged Android sender through the existing SSH receiver protocol.

## 1.2.2 — Stable

- Reduce Timing/Humanise tab corner radius to 6px.
- Apply 4px corners to all sender/receiver action buttons, including icon-only, compact, primary and danger actions.
- Preserve palette, readable normal/hover/pressed/disabled states, native ttk focus/keyboard behavior and image cleanup.
- Update all five role branches and documentation as a stable patch release.

## 1.2.1 — Stable

- Promote the reviewed 1.2.1-beta build to stable; remove the prerelease suffix from application and installer metadata.
- Fix a Windows launcher-test cleanup race by waiting for the fixture process to exit before deleting its working directory; product launch behavior is unchanged.
- Retain IPv4-only sender settings, token-above-ports layout, rounded Timing/Humanise tabs, exact input, SSH recovery, receiver controls and logo styling.
- Advance all five role branches and documentation together. Publish v1.2.1 as the latest stable release with tested role source archives and exact verification records.
- Preserve settings, OS credential-store identities, private visibility and branch names. No new runtime behavior or protocol changes are introduced.

## 1.2.1-beta

- Make sender connections IPv4-only. Remove IP-version selection and the Sender IP field from Settings; ignore legacy IP-family/sender-address config keys while retaining other settings and protected credentials.
- Move Receiver token immediately above the Local Port / Receiver Port row.
- Replace square Timing/Humanise tabs with compact rounded tabs in the existing palette, retaining native ttk keyboard navigation, visible focus, value persistence and image cleanup.
- Remove the explanatory mistake paragraph from the main sender page; corrected mistakes and random pauses continue to work together.
- Add regression coverage for legacy-config migration, fixed IPv4 connection resolution, IPv6 rejection, simplified Settings/Cancel, tab navigation and lifecycle.
- Advance all five role branches and documentation together as a tested beta prerelease.

## 1.2.0-beta

- Handle Paramiko channel-open/transport failures inside the sender forwarder; show an actionable receiver-port/SSH-forwarding error and clear peer status through the existing health monitor, without replaying uncertain keys.
- Close the SSH client when the initial forwarding probe fails; prevent further requests on a failed tunnel until explicit reconnection.
- Rename Mistakes to Humanise and group fixed/random character pauses, pause durations and Introduce typing mistakes together; Timing retains WPM and start countdown.
- Refresh sender Settings with paired Receiver IP/SSH Port and Local Port/Receiver Port rows, a keyboard-accessible IPv4/IPv6 switch beside Sender IP, and Save/Cancel actions.
- Reuse an open Settings dialog; Cancel/Escape preserve saved settings and credentials. Keep the OS credential store and legacy config paths unchanged.
- Add a subtle 10% opacity shadow behind header/About logos in both apps, preserving mark dimensions and image cleanup.
- Add regressions for the reported SSH exception, dropped transports, initial-probe cleanup, Settings validation/cancellation, toggle persistence, compact layout and combined Humanise controls.

## 1.1.0-beta.1

- Replace custom tooltip cards with native AppKit tooltip regions on macOS and standard Windows tooltip controls.
- Use a small system-font/resource fallback on Linux or when native integration is unavailable.
- Remove keyboard-focus popups; keep hover help and clean up native registrations/timers when controls close.
- Include the new native adapter in all platform installers and verify registration, resizing, ABI and fallback cleanup.

## 1.1.0-beta

- Add atomic receiver token rotation, icon-only Copy/Refresh with tooltips and receiver-side Disconnect, preserving explicit arming.
- Add authoritative intended word/character/UTF-8 transfer totals and rate on both endpoints; exclude corrected typo/backspace events.
- Apply Superdesign green/red/grey status tags, compact receiver details, bottom-right tray minimization and readable disabled/pressed button colors.
- Add hover/focus tooltips to all application buttons, including compact About actions.
- Rename the private GitHub repository to GhostKeys, preserve branch/config identities and migrate trusted legacy update origins; display the existing logo in role READMEs.
- Add native GUI, token/auth, transfer-order, tooltip/contrast and repository-migration regression coverage.

## 1.0.0-beta.1

- Reuse and focus a single About dialog per application; clear its reference on Close or Update.
- Add live sender word/character counts covering edits, clipboard actions, undo and Unicode text.
- Replace unbounded random-pause coin flips with bounded 1–N-character intervals, independent from corrected-mistake randomness; show pause configuration and countdown explicitly.
- Verify combined mistakes/random pauses, fixed/off modes, pause/resume and repeated About activation.
- Advance the beta prerelease; macOS build metadata advances to 1.0.0b2.

## 1.0.0-beta

- Add fixed application-health polling, bounded status expiry and shutdown-state handling; clear stale remote arming and distinguish local readiness from peer connectivity.
- Add functional Xorg right-click menus and left-click restore, current Pillow rendering, tray host loss recovery and Show/Minimize/Quit across role menus.
- Compact About actions, add its logo, remove dialog icon credits; enlarge header mark 25% and reduce title to 13 points.
- Add native X11 tray-event, heartbeat/shutdown, branding/layout and beta-bundle metadata regression coverage; update all role guides.
- Publish as a tested beta prerelease with SemVer tag 1.0.0-beta.

## 0.16.0

- Rename visible app/launchers to GhostKeys; add original ghost-and-keyboard logo and exact tagline.
- Restore windows through native Mac tray menus, other-platform tray Show actions, and shortcut relaunch/single-instance IPC.
- Sender highlights in-flight and acknowledged text with Unicode-aware positions.
- Move Quit to the right of About; place sender tray minimization at bottom right.
- Preserve legacy settings/credential IDs and migrate owned launchers.

## 0.15.0

- Sender: authenticated remote Arm/Disarm, explicit Quit, fresh connection identities, ordered arming updates and graceful disconnect cleanup.
- Add offline Microsoft Fluent Color/recolored action images and application icons with MIT notices.
- Add Mac desktop application links and improve Linux/Windows graphical launchers.
- Add per-role native-OS CI, UI/clipboard/control, repeated-session stability and launcher checks.
- Stable release tags are published only after verification.

## 0.14.0

- Compact dashboard-inspired teal/navy desktop layouts and two-line connection summaries.
- Move Update into About on both endpoints.
- Add persisted receiver listening-port settings with immediate rebinding and collision handling.
- Add SSH-port reference setting; OS SSH-service configuration remains external.

## 0.13.0

- Show IP-only sender/receiver connection details, explicit port labels and SSH status dots.
- Save selected IPv4/IPv6 address in Settings; display route addresses from the SSH socket.
- Optional corrected typing mistakes using native Backspace events.
- Whole-millisecond timing fields; green Armed/Disarmed tags on both endpoints.
- Separate active-session errors from Disarmed errors; advertise running receiver version/capabilities and retain arming until manual Disarm or Quit.

## 0.12.0

- Redesign sender/receiver layouts with consistent spacing, grouped controls and state feedback.
- Add editor clipboard toolbar, field context menus and explicit cross-platform clipboard shortcuts.
- Preserve receiver arming until explicit Disarm; focus/escape/disconnect/session end no longer disarm.
- Add About dialog with repository and developer credit.

## 0.11.1

- Receiver: add Copy Token button with clipboard confirmation and failure feedback.
- Sender: version alignment; protocol unchanged.

## 0.11.0

- Add Update button to sender and receiver, locked to the installed role branch.
- Record installation source, fetch/fast-forward Git updates, refresh Python dependencies and desktop launchers.
- Protect settings/tokens and refuse updates during active use or with modified/divergent sources.
- Add offline updater integration tests.

## 0.10.0

- Sender: verified SSH tunnel from Settings, OS credential storage, live authenticated connection status and text throughput.
- Sender: millisecond countdown and pause settings, 400 WPM maximum, fixed/random pauses, exact-position pause/resume with remaining delay retained.
- Receiver: persistent token, single-sender connection ownership and heartbeat disconnect detection, peer metadata and throughput display.
- Receiver: tray/menu-bar controls, desktop launcher, Mac Applications bundle; arming remains local and has no expiry timer.
- Windows receiver: correct native INPUT union size for SendInput.
- Role-specific protocol/playback tests and installation documentation.

## 0.9.0

- Initial millisecond timing, 400 WPM, playback pause/resume and connection metadata.

## 0.8.0

- Initial separate Windows/Linux senders and macOS/Windows/Linux receivers over an SSH-forwarded loopback protocol.

## Unreleased — cross-platform humanised batches

- Added explicit Character/Batch mode and 2–64 character jobs to senders.
- Receivers pace jobs locally with randomized pauses and corrected mistakes; stop/disarm/focus/session safeguards retained.
- Humanise becomes read-only in Batch mode without discarding its values.
- iOS roles compile only and remain hardware untested; no stable release is asserted.
