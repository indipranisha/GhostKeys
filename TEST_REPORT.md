# iOS Sender test report

**Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

## Current physical-device result

Both installed 2.5.1 roles passed their scoped exact-destination checks on the iPhone 16 Pro. The Receiver run also verified Batch pause/resume and disarmed rejection. [Read the full report and limitations](IOS_HARDWARE_VALIDATION_2.5.1.md).

## Historical reports (original dates and scope)

# iOS sender 2.1.0 candidate validation

Date: 2026-12-05. This report covers the isolated `work/sender-ios-2.1.0` development branch, not a stable release.

## Passed

- Xcode 26.6 with iOS 26.5 SDK: simulator build using `CODE_SIGNING_ALLOWED=NO` succeeded for arm64 and x86_64. The [exact-commit GitHub macOS runner](https://github.com/indipranisha/GhostKeys/actions/runs/47539961544) also passed an unsigned Release simulator build.
- The app installed and launched on an iPhone 17 Pro iOS 26.5 simulator. Visual screenshot review found and resolved launch-screen letterboxing. The final screenshot shows the main controls, editable text area, and typing settings without clipping at the default font size.
- Build-time inspection confirmed the SSH host key is checked against an explicitly provided OpenSSH public key. Password and receiver token are stored with device-only Keychain accessibility.
- Source-level protocol inspection confirms each send uses the receiver's `begin`, `key`/`corrected_key`, and `stop` operations, with receiver feature checks. Spaces and line breaks travel as individual key operations. This is not a live interoperability result.
- Source review found and fixed two lifecycle risks: long pauses could outlast the receiver lease, and a timed-out SSH child channel could complete the same response promise twice. The revised code builds; live timeout and long-pause tests remain open.

## Open gates

- No valid Apple code-signing identity is installed. Physical device installation and IPA distribution were not run.
- Live SSH authentication/forwarding to a receiver, focus changes, reconnection, repeated sends, background transitions, and full preference persistence have not been tested on a phone.
- Android 12 receiver and desktop receiver interoperability with this iOS sender remain unverified.
- Accessibility, larger font sizes, VoiceOver, dark appearance, extended stability, latency, battery, and resource measurements remain unverified.
- Swift 5 mode compiles the app; Swift 6 strict concurrency verification remains open.
- No stable release should be published until the applicable gates in `RELEASE_WORKFLOW.md` pass.

## Test package preparation

Release simulator and unsigned Release generic iOS device builds were executed successfully again with Xcode 26.6. The test distribution includes a simulator app and a command launcher; a physical iPhone IPA cannot be produced without Apple signing/provisioning. Existing simulator/source checks remain applicable to the unchanged sender logic. Live physical SSH interoperability remains open.

## Sender transport and credential fixes

Review during SSH testing found channel creation outside the network event loop, which the NIOSSH API documents as unsafe. Channel creation is now scheduled on that loop, bounded by an eight-second timeout, and late channels are closed. The exact production SSHTransport source was compiled into a native test executable: password authentication, pinned ECDSA host key, direct-tcpip forwarding and a six-character `A  B\nC` text protocol exchange passed; a different host key was rejected. This used a recording HTTP backend, not a physical receiver or OS input. The initial fixture's HTTP/1.0 response was corrected to match the receiver protocol's HTTP/1.1 before the passing run.

Keychain writes no longer delete existing values before replacing them or silently ignore an OSStatus failure. A failed secret save returns an error before persisting preferences and attempts to restore prior secret values. Simulator builds use a test-only Keychain entitlement selected for the simulator SDK; physical-device provisioning is unchanged. An XCTest on iPhone 17 Pro / iOS 26.5 saved fixture credentials, created a new SenderModel, verified reload and restored the previous profile. It passed with the current source. The entitlement is not a device signing identity.

Release simulator and unsigned generic iOS device compilation passed after the transport/credential changes. The simulator installer must ship the built simulator app, including its Xcode-injected simulator entitlements. Physical hardware installation still requires Apple signing.

Settings failure isolation: the Settings form now applies a draft through a snapshot/rollback operation. A rejected save restores the active profile/password/token as well as retaining the saved profile, so cancelling after a failed save cannot activate an unsaved draft. A second XCTest covers invalid-port rejection and active/persisted profile preservation. CI uses one Debug simulator test build to avoid recompiling all SSH dependencies in both Release and Debug; the distributed universal Release simulator package is built and verified locally. CI artifact architecture follows the test runner's simulator.

Zero countdown persistence was also corrected: a stored zero is now distinguished from an absent setting rather than being reset to the 1000 ms default. The credential reload test includes that valid zero value and restores the previous countdown afterwards.

Final local XCTest evidence: both credential/countdown persistence and rejected-draft isolation passed (2 tests, 0 failures, 0 skips). The final universal Release simulator app and unsigned device-target app compiled successfully.

## iOS Sender UI refresh — 7 December 2026

Local 2.3.0 development build; no version bump, tag or remote publication. The Sender now includes the seven editing actions, native UIKit selection/undo, a compact card layout, Timing/Humanise/Batch panels, accessible icon controls, Android-aligned header colours, logo shadows and a safe End session action. System colours retain dark appearance support. SSH, protocol, credential storage and typing-engine sources are unchanged.

The final simulator test run passed all five tests: credential persistence, rejected-settings isolation, Unicode/spacing-preserving clipboard editing, undoable/redoable Clear, and mutation locking during playback. The signed Release iPhone build succeeded and installed on the connected iPhone. Physical UI automation is recorded separately below; successful compilation and editor tests do not close the outstanding end-to-end Sender transport acceptance gate.

Physical iPhone UI validation passed on the final installed Release build: all seven editing actions were present; pasted Unicode/multiline text matched exactly; Clear/Undo/Redo and Select all/Cut/Paste completed successfully; Humanise and Batch fields opened; and the End session confirmation could be cancelled without losing the document. Switching preference panels now dismisses the editor keyboard. The physical UI workflow passed after the final installation. This was a disconnected editor/UI test, not a new network typing benchmark. Screenshots were inspected; broad Dynamic Type, VoiceOver, dark-appearance and extended stability sweeps remain unexecuted for this refresh.

### Timing/status/Settings follow-up

Moved WPM/countdown into Timing; made Pause/Stop persistent with state-dependent enablement; added a bottom connection/details card with acknowledged-text statistics and rates; replaced placeholder-only Settings fields with persistent labels; implemented Apple VisionKit QR scanning with Camera permission and unsupported/denied handling. QR parsing accepts the same five-field `ghostkeys-ssh` v1 payload as Android, validates all imported values, and only changes the Settings draft. Seven simulator tests passed, including valid pairing and malformed/version/credential-injection rejection. The signed Release device build passed. Live camera decoding of a physical QR has not been exercised; parser tests do not constitute a live scan. The earlier transport acceptance and cleanup limitations remain separate from these UI tests.

The final installed iPhone build passed the targeted physical UI test: Pause/Stop are present and disabled when idle; WPM/countdown appear in Timing and are absent from Humanise; the bottom connection panel is present; all seven Settings labels and the QR button are present. Settings screenshot inspected. Camera-based decoding remains untested.

## Current publication evidence

Earlier dated results are historical. [Current physical validation, cleanup and remaining acceptance gates](IOS_PUBLICATION_2.3.0.md) supersede earlier statements that no signing identity or phone is available.

## Physical end-to-end validation — 7 December 2026

The locally patched, development-signed 2.3.0 Sender passed a direct Xcode workflow on the connected iPhone 16 Pro: pinned SSH connection, arming, Character typing, Batch/Humanise typing, pause/resume, disarming and disconnection. Character source: 49 characters, repeated spaces, newlines and `Café ✓`. Batch source: 27 characters in eight-character batches, random 80–140 ms pauses with an interval of four, and 100% ASCII-letter correction. The batch emitted 20 correction/backspace sequences. The newly received text matched both sources exactly in the native Mac test field. An existing 49-character fixture prefix was preserved; comparisons checked the appended test text and the independently recorded native event stream. No native events occurred during the measured 2.003-second paused interval. These are functional samples, not throughput benchmarks.

The test found a keyboard dismissal usability gap. A native editor Done accessory and a SwiftUI numeric-keyboard Done toolbar now expose the playback controls after editing. Signed Release compilation and installation passed. The final direct physical workflow exercised both dismissal paths, and all seven simulator regression tests passed after the fix.

Earlier unsuccessful attempts were caused by test-controller interactions with covered fields, a stalled Xcode device service, and macOS locking during setup. The focus guard rejected the login screen and prevented typing; security checks were preserved. The final passing workflow used a scoped keep-awake assertion and an isolated receiver endpoint with a disposable login. Existing release classifications and broader acceptance gates remain unchanged; this local patch has not been published as a new release.

Cleanup completed after validation: the owner removed the temporary iPhone certificate profile and native UI checks verified its absence; the test runner was uninstalled and its absence checked. Disposable Sender credentials were cleared through Settings, normal typing defaults restored, and both app editors/drafts reset. Temporary Mac test services and the keep-awake assertion were stopped. The Mac double-space punctuation preference remained enabled. Both signed apps remain installed. Normal Receiver operation requires a configured, trusted HTTPS relay; the temporary validation relay is stopped.

## 2.3.1 release validation

The 2.3.0 physical Character/Batch/Humanise, exact-destination, pause/resume and cleanup results remain applicable: 2.3.1 only advances iOS version/build metadata around the already-tested Done-control patch. Both Release device apps were rebuilt, code signatures verified, and provisioning checked. The 2.3.1 packages use Personal Team provisioning restricted to the registered iPhone, expiring 14 December 2026 at approximately 01:58 IST. New release-head CI and install/launch results are reported separately; compilation is not a new transport benchmark.

### 2.3.1 final simulator verification

All seven Sender simulator tests passed on the local Apple Silicon Mac after the 2.3.1 version update. GitHub’s arm64 runner job could not acquire a host because of reported capacity constraints; the same workflow now uses the macOS 26 Intel runner already available to Receiver CI. This changes CI infrastructure only, not the shipped application. Final CI evidence is attached to the release.

The first Intel CI run built the app and passed credential/QR tests, but its cold simulator startup plus build exceeded the 20-minute step budget as editor tests began. CI now boots the simulator concurrently with build-for-testing, then runs the complete suite using test-without-building, with a 35-minute limit and separate boot/build/test diagnostics. No test is disabled and no runtime code changes.

## 2.4.0 standardization validation

Signed Release and simulator builds passed locally. Sender simulator suite: eight tests, including stable-release discovery. Receiver Swift protocol/local arming, relay-probe validation and seven Python relay tests passed. The Receiver simulator home screen was visually inspected. New 2.4.0 UI/local controls have not been physically exercised on every iOS target; prior physical 2.3.0 core transport evidence is historical.

Current README/installation/index links, role manifests, version metadata and shell/Python syntax were checked. Source-only secret scanning passed. Final CI, source commits and package digests are attached to the 2.4.0 release. No general public iOS installation or signed/notarized offline desktop package is claimed. Full battery/performance/accessibility and fresh all-platform hardware matrices were not run for this UI/documentation pass.
