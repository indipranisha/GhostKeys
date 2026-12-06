# Humanised Batch build report — sender-macos

Scope: explicit Character/Batch mode, 2–64 character jobs, receiver-paced speed/pauses/corrected mistakes, retained read-only Humanise settings, per-session cursors, progress polling and no automatic replay. Platform-specific input backends and credential stores are preserved.

## Local evidence

Full local suite: 96 tests, 2 platform skips. Final v2-only cancellation change shares the tested connection implementation with Linux/Windows. Native macOS CI repeats the suite on this commit.

Python syntax and whitespace checks passed for changed source. Native CI is triggered by the branch push; inspect the GitHub Actions run for that source commit for its outcome. Local shared-code tests are not substitutes for native OS or physical device testing. No Cloudflare configuration was modified. Earlier 8.62 s LAN / 19 s Cloudflare exact-output measurements were user reports for the previous implementation and do not validate all platforms or enabled humanisation.

## iOS hardware requirement

Both iOS roles remain **hardware untested**. At every build update, request an iPhone/iPad model and iOS version until the user identifies hardware to test or says to stop asking. Current response: no hardware available. See [IOS_HARDWARE_TESTING.md](IOS_HARDWARE_TESTING.md).

## Distribution

This is a branch update, not a newly tagged stable release. Version identifiers and the latest stable release are unchanged. Use the existing role installer/source checkout; Android test APKs and unsigned iOS simulator packages are review artifacts. iOS device installation still requires appropriate signing. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md) and the role's installation guide.

## macOS CI clipboard fixture

The first native sender CI run stalled at the first clipboard-count test and reached its job timeout. On the disposable CI runner, sender tests now seed their own clipboard fixture instead of reading another application's previous clipboard, which can require a headless macOS privacy prompt. Local tests continue preserving the user's existing clipboard. CI also prints periodic stack traces if a test stalls; no production permission or security control was bypassed, and no test was skipped.
