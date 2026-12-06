# Humanised Batch build report — sender-macos

Scope: explicit Character/Batch mode, 2–64 character jobs, receiver-paced speed/pauses/corrected mistakes, retained read-only Humanise settings, per-session cursors, progress polling and no automatic replay. Platform-specific input backends and credential stores are preserved.

## Local evidence

Full local suite: 96 tests, 2 platform skips. Final v2-only cancellation change shares the tested connection implementation with Linux/Windows. Native macOS CI repeats the suite on this commit.

Python syntax and whitespace checks passed for changed source. Native CI is triggered by the branch push; inspect the GitHub Actions run for that source commit for its outcome. Local shared-code tests are not substitutes for native OS or physical device testing. No Cloudflare configuration was modified. Earlier 8.62 s LAN / 19 s Cloudflare exact-output measurements were user reports for the previous implementation and do not validate all platforms or enabled humanisation.

## iOS hardware requirement

Both iOS roles remain **hardware untested**. At every build update, request an iPhone/iPad model and iOS version until the user identifies hardware to test or says to stop asking. Current response: no hardware available. See [IOS_HARDWARE_TESTING.md](IOS_HARDWARE_TESTING.md).

## Distribution

This is a branch update, not a newly tagged stable release. Version identifiers and the latest stable release are unchanged. Use the existing role installer/source checkout; Android test APKs and unsigned iOS simulator packages are review artifacts. iOS device installation still requires appropriate signing. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md) and the role's installation guide.

## macOS CI editor event isolation

Periodic stack traces located a native CI stall inside Tk update during the editor-count test, before clipboard access. The editor-only test now cancels the recurring connection poll so a slow runner can drain editor events without continually rescheduling connection work. Connection polling remains covered by separate live-monitor tests. CI owns its disposable clipboard fixture; local tests preserve the user's clipboard. No production timing, permissions or security control changed, and no test was skipped.
