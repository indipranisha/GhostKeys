# iOS Receiver test report

**Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

## Current physical-device result

Both installed 2.5.1 roles passed their scoped exact-destination checks on the iPhone 16 Pro. The Receiver run also verified Batch pause/resume and disarmed rejection. [Read the full report and limitations](IOS_HARDWARE_VALIDATION_2.5.1.md).

## Historical reports (original dates and scope)

# iOS receiver transport test report

Local Xcode 26.6 / iOS 26.5 SDK: Debug and Release simulator builds passed. Unsigned Release generic iOS device compilation also passed. The Release simulator app installed and launched on iPhone 17 Pro / iOS 26.5. No Apple code-signing identity or physical phone is available, so no installable physical-iPhone IPA was produced.

Seven Python relay tests passed: unavailable keyboard, command acknowledgement/re-delivery, missing acknowledgement cleanup, exclusive keyboard lease, invalid token/operation rejection, and certificate-validated HTTPS integration with the production Swift protocol engine and a fixture sink. A separate Swift protocol executable passed Space/Return preservation, correction, counters, arming, client ownership, lease expiration and session rejection assertions.

Live simulator UI testing enabled the keyboard and Full Access, verified local keys with repeated spaces and Return, imported disposable relay settings through iOS's normal paste permission, and connected the real keyboard URLSession client to a local HTTPS relay. The fixture's temporary CA was trusted only in the simulator. Live commands connected, armed, began a session, typed `A  B\nC`, corrected `x` to `d`, stopped and disconnected. The actual host text field showed exactly `A  B\nCd`; replies reported 7 characters, 3 words and 7 text bytes. After leaving the app, a connection attempt was rejected once the keyboard lease expired. No personal text or credential was used.

The final arm/disarm idempotence adjustment passed the protocol suite and final Release simulator rebuild. Native simulator insertion was tested before that small adjustment. API replies acknowledge proxy calls, not host-app persistence. Existing desktop SSH forwarding tests are prior evidence, not a newly executed full SSH-to-iPhone test.

Open gates: physical iPhone/iPad installation and SSH→relay→keyboard interoperability, signing/provisioning, secure-field/OEM app variation, extensive reconnect and focus-change cycles, accessibility/font-scale matrix, long-duration resource and battery assessment, and high-WPM benchmarks. This is a test candidate, not stable mobile acceptance. See TRANSPORT_SETUP.md.

Local-network privacy follow-up: Apple's TN3179 requires the usage description on the containing app, not the extension. The description was moved accordingly, and the companion app now has an explicit foreground HTTPS health check so iOS can request Local Network permission before the extension connects. The authenticated health endpoint does not claim the keyboard lease; a test verifies that separation. Native probe validation tests reject HTTP, URL credentials, paths, queries and invalid tokens before any network request. Final Release simulator compilation and app Info.plist validation passed. The actual physical-device permission prompt remains untested; simulator localhost networking does not prove it. Test 2 supersedes Test 1's permission setup.

Arming lifetime: controllers now share a process-level receiver engine, so recreating a keyboard controller does not itself clear arming. Existing protocol assertions verify arming survives disconnect. OS extension-process termination still clears memory and requires rearming. Full physical lifecycle acceptance remains open.

## Current publication evidence

Earlier dated results are historical. [Current physical validation, cleanup and remaining acceptance gates](IOS_PUBLICATION_2.3.0.md) supersede earlier statements that no signing identity or phone is available.

## Physical end-to-end validation — 7 December 2026

The installed, development-signed 2.3.0 Receiver passed the direct Xcode workflow on the connected iPhone 16 Pro. The production Mac Sender transport sent commands through pinned SSH and a certificate-validated HTTPS relay to the actual iOS keyboard extension and companion preview field. The actual field text was read by XCTest and decoded independently on the Mac for strict source comparison.

- Character: all 51 source characters matched exactly, including repeated spaces, Return and `Café ✓`; transmission completed in 4.045 seconds.
- Batch/Humanise: all 27 source characters matched exactly in 5.899 seconds, including a deliberate 1.2-second pause; eight paused progress snapshots were stable. Eight-character batches used random 80–140 ms pauses with an interval of four and 100% ASCII-letter corrections.
- Stop halted after two acknowledged characters. The final field matched the acknowledged prefix exactly; later snapshots stayed unchanged. Stale-session keys and disarmed begin requests were rejected. Remote input was disabled at the end.

The containing app's foreground TLS health check passed after the owner enabled temporary CA trust and keyboard Full Access. These are small functional tests, not performance limits or App Store acceptance. The Receiver source was unchanged. Simulator test results remain separate from these physical results. Earlier statements that physical core interoperability is untested are superseded by this dated section; broader lifecycle, accessibility, high-WPM and resource gates remain open.

Cleanup completed after validation: the owner removed the temporary iPhone certificate profile and native UI checks verified its absence; the test runner was uninstalled and its absence checked. Disposable Sender credentials were cleared through Settings, normal typing defaults restored, and both app editors/drafts reset. Temporary Mac test services and the keep-awake assertion were stopped. The Mac double-space punctuation preference remained enabled. Both signed apps remain installed. Normal Receiver operation requires a configured, trusted HTTPS relay; the temporary validation relay is stopped.

## 2.3.1 release validation

The 2.3.0 physical Character/Batch/Humanise, exact-destination, pause/resume and cleanup results remain applicable: 2.3.1 only advances iOS version/build metadata around the already-tested Done-control patch. Both Release device apps were rebuilt, code signatures verified, and provisioning checked. The 2.3.1 packages use Personal Team provisioning restricted to the registered iPhone, expiring 14 December 2026 at approximately 01:58 IST. New release-head CI and install/launch results are reported separately; compilation is not a new transport benchmark.

## 2.4.0 standardization validation

Signed Release and simulator builds passed locally. Sender simulator suite: eight tests, including stable-release discovery. Receiver Swift protocol/local arming, relay-probe validation and seven Python relay tests passed. The Receiver simulator home screen was visually inspected. New 2.4.0 UI/local controls have not been physically exercised on every iOS target; prior physical 2.3.0 core transport evidence is historical.

Current README/installation/index links, role manifests, version metadata and shell/Python syntax were checked. Source-only secret scanning passed. Final CI, source commits and package digests are attached to the 2.4.0 release. No general public iOS installation or signed/notarized offline desktop package is claimed. Full battery/performance/accessibility and fresh all-platform hardware matrices were not run for this UI/documentation pass.
