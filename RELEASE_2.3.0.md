# GhostKeys 2.3.0 — receiver-android

> Historical report. **Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

## Changes

This release synchronizes all ten OS/role branches to 2.3.0. Humanised batch protocol v2 supports Character/Batch selection, 2–64 source-character batches, receiver-paced 1–800 WPM, retained Humanise settings, random pauses, corrected mistakes and acknowledged progress. Update both endpoints for v2; legacy Character operation remains available. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md).

Authentication, host-key checks, credential storage, focus checks and cancellation remain in place. Input is never automatically replayed after an ambiguous acknowledgement. Network latency can still delay job boundaries and controls. Humanisation intentionally increases total typing duration. Existing 8.62 s LAN / 19 s tunnel values are prior user measurements, not new measurements for this release.

## Installation and upgrade

Use the matching role asset at [v2.3.0](https://github.com/indipranisha/GhostKeys/releases/tag/v2.3.0), or this branch's [installation guide](HOW_TO_INSTALL.md). Desktop installers are online setup packages and require Internet access; they are not self-contained signed applications. Public GitHub downloads need no token. Preserve settings and credential stores when replacing launchers. Android release APKs use the existing signing key and a higher version code. iOS source/simulator packages are not device-installable IPAs; device installation requires Apple signing and provisioning.

## Validation and limitations

Shared/runtime changes passed the previous branch CI runs documented in BATCH_BUILD_REPORT.md. Version and packaging changes require final-head CI before publishing. Both iOS builds remain **hardware-untested** by explicit request; any limited device checks are documented separately and do not remove that label. No comprehensive physical iOS validation is claimed. See [IOS_HARDWARE_TESTING.md](IOS_HARDWARE_TESTING.md).

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).
