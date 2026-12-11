# iOS publication — 7 December 2026

> Historical report. **Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.


Application version: 2.3.0. Publication is a prerelease test build, not stable acceptance. Both branches retain the hardware-untested release classification until remaining acceptance gates close.

## Verified evidence

- Sender: seven simulator tests passed (credentials, settings rollback, editing/history/playback locking and QR validation). Signed Release device build and installation passed. Physical UI checks passed for editing controls, preference panels, persistent Pause/Stop, connection footer, Settings labels and QR entry point.
- Sender transport: physical SSH authentication and arming passed. All 53 native emitted characters matched the source in 11.0127 seconds. Exact destination acceptance remains pending: TextEdit's double-space punctuation transformed the destination; the final retest was interrupted. Do not interpret native emission as exact destination acceptance.
- Receiver: physical Character typing matched all 51 source characters in 4.657 seconds; Batch/Humanise matched all 27 source characters in 4.745 seconds. Pause/resume, Stop, stale-session rejection and remote disable passed. These are small functional samples, not throughput benchmarks.
- Cleanup: Mac double-space punctuation restored to enabled; temporary iPhone relay certificate profile removed and absence verified.

## Open gates

Sender final exact-destination transport test, live camera QR decoding, broad accessibility/font/dark-mode sweeps, prolonged lifecycle/reconnection and battery/resource assessment remain unexecuted. The temporary test certificate is no longer trusted: configure your own trusted HTTPS relay certificate for Receiver use. Receiver is an iOS custom keyboard, not a system-wide HID device; remote insertion requires the selected keyboard, Full Access and an active relay.

## Distribution

Simulator ZIPs run on a Mac with Xcode, not a physical phone. Source ZIPs can be built with your own Apple signing team. Locally signed Personal Team apps were installed for testing; those provisioning profiles are not public distribution credentials. No App Store/TestFlight or generally installable IPA is provided. Public downloads require no GitHub token.
