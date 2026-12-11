# Humanised Batch build report — sender-android

> Historical report. **Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

Scope: explicit Character/Batch mode, 2–64 character jobs, receiver-paced speed/pauses/corrected mistakes, retained read-only Humanise settings, per-session cursors, progress polling and no automatic replay. Platform-specific input backends and credential stores are preserved.

## Local evidence

Debug/release APK builds, debug instrumentation APK and lint passed. JVM tests: 13 passed. Android 15 emulator: SenderUiTest, 3 passed, including the new Batch segment. Network batch Unicode/options/no-replay cases covered in JVM tests.

Python syntax and whitespace checks passed for changed source. Native CI is triggered by the branch push; inspect the GitHub Actions run for that source commit for its outcome. Local shared-code tests are not substitutes for native OS or physical device testing. No Cloudflare configuration was modified. Earlier 8.62 s LAN / 19 s Cloudflare exact-output measurements were user reports for the previous implementation and do not validate all platforms or enabled humanisation.

## iOS hardware requirement

Both iOS roles remain **hardware untested**. At every build update, request an iPhone/iPad model and iOS version until the user identifies hardware to test or says to stop asking. Current response: no hardware available. See [IOS_HARDWARE_TESTING.md](IOS_HARDWARE_TESTING.md).

## Distribution

This is a branch update, not a newly tagged stable release. Version identifiers and the latest stable release are unchanged. Use the existing role installer/source checkout; Android test APKs and unsigned iOS simulator packages are review artifacts. iOS device installation still requires appropriate signing. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md) and the role's installation guide.

## CI idle-transport follow-up

The full network UI suite exposed stale idle pooled HTTP connections after long pauses. The pool now expires idle sockets after one second, before the receiver's three-second idle timeout. Input retries remain disabled. The real SSH UI regression now selects Batch/64 and covers Pause/Resume, background pause, Stop and reconnect. The startup test now waits for actual post-splash screen readiness instead of treating a temporarily absent Compose root as a valid empty splash. Final CI is rerun on this follow-up commit.

The follow-up Android 15 emulator run passed the full real SSH Batch/64 UI workflow. Recorded receiver output matched the entire source exactly (89 Unicode scalars / 90 UTF-16 editor units, including emoji, spaces and Return). Pause UI now becomes confirmed only after the remote pause acknowledgement and cursor snapshot. Unit tests, debug/release APKs and lint passed again. API 31/35/36 CI is rerun for this commit.
