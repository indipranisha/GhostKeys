# Humanised Batch build report — receiver-linux

> Historical report. **Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

Scope: explicit Character/Batch mode, 2–64 character jobs, receiver-paced speed/pauses/corrected mistakes, retained read-only Humanise settings, per-session cursors, progress polling and no automatic replay. Platform-specific input backends and credential stores are preserved.

## Local evidence

Local shared-code suite on macOS: 91 tests, 7 platform skips; a UI test initially lacked python-xlib in the Mac QA environment and passed after that dependency was supplied separately. Native Linux/X11 CI repeats the suite.

Python syntax and whitespace checks passed for changed source. Native CI is triggered by the branch push; inspect the GitHub Actions run for that source commit for its outcome. Local shared-code tests are not substitutes for native OS or physical device testing. No Cloudflare configuration was modified. Earlier 8.62 s LAN / 19 s Cloudflare exact-output measurements were user reports for the previous implementation and do not validate all platforms or enabled humanisation.

## iOS hardware requirement

Both iOS roles remain **hardware untested**. At every build update, request an iPhone/iPad model and iOS version until the user identifies hardware to test or says to stop asking. Current response: no hardware available. See [IOS_HARDWARE_TESTING.md](IOS_HARDWARE_TESTING.md).

## Distribution

This is a branch update, not a newly tagged stable release. Version identifiers and the latest stable release are unchanged. Use the existing role installer/source checkout; Android test APKs and unsigned iOS simulator packages are review artifacts. iOS device installation still requires appropriate signing. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md) and the role's installation guide.

## CI scheduler follow-up

macOS CI exposed brittle fixed 40 ms / 3 s test waits. The tests now poll completion with bounded deadlines. The legacy 750 ms runtime cutoff was retained and now has an explicit slow-backend test verifying exact partial acknowledgement and duplicate rejection. Slow CI scheduling may exercise that safe cutoff rather than completing all 16 legacy characters; this is checked explicitly. No runtime safeguard was relaxed.
