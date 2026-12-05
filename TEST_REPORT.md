# Android receiver 2.1.0 candidate validation

Date: 2026-12-05. This report is for the isolated `work/receiver-android-2.1.0` development branch, not a stable release.

## Passed

- Local JDK 17 / Android SDK 36: `:app:assembleDebug`, `:app:assembleRelease`, `:app:lintDebug`, and `:app:connectedDebugAndroidTest` passed on the API 35 Google APIs ARM emulator. The release APK is unsigned.
- GitHub Actions [candidate source build](https://github.com/indipranisha/GhostKeys/actions/runs/47473836245) passed for the earlier code revision, after updating Android SDK setup. The final UI and test changes require a fresh CI run.
- The instrumentation test verified bearer-token rejection, one connected sender, token rotation, receiver feature reporting, and arming persistence through a disconnect.
- With the GhostKeys input method selected and a multiline debug text field focused, a local forwarded test sent `A B\nC`. The field contained exactly `A B` then a line break then `C`, with the receiver reporting 5 acknowledged characters and 3 words. A corrected-key operation appended `D`, producing `A B\nCD`. The next sender connection still reported Armed; manual Disarm cleared it.
- Visual inspection of the Android 15 emulator screenshot confirmed the receiver token is masked on the main page. The final compact layout, controls, and status chips fit the emulator screen without overlap.

## Open gates

- The local forwarded test bypassed an actual SSH server. End-to-end SSH authentication and forwarding on a physical Android phone remain unverified.
- Android 12/API 31 and newer API 36 device tests remain open. No physical device was attached.
- Accessibility, TalkBack, large-font, dark-mode, low-memory, extended background lifecycle, battery, startup and latency measurements remain open.
- The production signing identity and signed upgrade test are not configured for this new receiver package.
- No stable release or tag should be published until the relevant gates in `RELEASE_WORKFLOW.md` pass.
