# Built-in SSH feature preview — 2.2.0

Status: feature candidate; stable platform family remains 2.1.2.

## Current verification (2026-12-06)

- JVM tests: six passed (password verifier, abuse limits, independent SSH client forwarding restrictions, existing update selection).
- Android Lint and debug/release APK builds: passed locally, Java 17 / SDK 36.
- API 35 emulator: real Android Keystore SSH handshake, password authentication, restricted forwarding, HTTP token verification, exact keyboard spaces/Return and focus invalidation; foreground lifecycle, notification Stop/restart, settings Cancel and secret persistence checks.
- Physical preview test is opt-in and skipped by the default suite. No new physical-device behavior is claimed here.
- Added runtime dependency OSV query: no known advisory matches returned at assessment time; not a security certification.
- No load, battery-drain, OEM background longevity or prolonged wireless reliability measurements yet. Android 12/16 CI results will be recorded after execution.

## Important limits

This is a restricted keyboard transport, not a terminal server. No shell, exec, SFTP/SCP, remote forwarding or arbitrary destination forwarding. Explicit foreground notification and Start are required. Android keyboard selection and arming safeguards remain mandatory. Keystore identity is persistent until app data/key removal. The isolated preview disables in-app updates and uses its own package/data/backend port.

## Historical 2.1.2 evidence

# Android receiver 2.1.2 completion verification

Final application commit: `3565334f566e74113bd0b9c6d35388129783a8ca`.

- [Hosted build/lint/unit and API 31/36 instrumentation passed](https://github.com/indipranisha/GhostKeys/actions/runs/47613780762). Two update-selector unit tests and three instrumentation cases cover version/auth/token/single sender/arming, real loopback delivery through the selected IME, repeated spaces, Return, correction/counts, editor-close rejection and system-bar insets.
- Local API 35: three instrumentation cases passed after the lifecycle fix. Lint, debug/release builds and update-selector tests passed locally.
- Production owner signing certificate was verified; APK v2/v3 verification and 16 KB ZIP alignment passed. The non-debuggable signed release installs and starts on the local emulator; debug-only target Activity is excluded. Non-signature ZIP contents match the exact successful source CI APK.
- A visual comparison found/fixed header overlap with system bars. The new inset assertion passed on API 31/36. Final runtime uses generated BuildConfig version metadata.
- The first API 36 editor-close test failed. Session revisions now also invalidate on input-view finish, IME unbind and window hide. The corrected API 36 gate passed; arming remains unchanged.
- Tracked source secret scan passed; no signing key/password is committed. No runtime dependency was added for update metadata. APK size/checksums and final documentation-only source differences are recorded in the release verification asset.

Physical-phone SSH/Termux interoperability, battery/background restrictions, long-session throughput and broader hardware UX are unverified. No performance/battery measurements are fabricated. This is a signed candidate, not physical-device production acceptance. Automatic updates offer stable receiver releases only; candidates are installed manually.

## Earlier evidence

# Android receiver 2.1.0 candidate validation

Date: 2026-12-05. This report is for the isolated `work/receiver-android-2.1.0` development branch, not a stable release.

## Passed

- Local JDK 17 / Android SDK 36: `:app:assembleDebug`, `:app:assembleRelease`, `:app:lintDebug`, and `:app:connectedDebugAndroidTest` passed on the API 35 Google APIs ARM emulator. The release APK is unsigned.
- GitHub Actions [candidate source build](https://github.com/indipranisha/GhostKeys/actions/runs/47473836245) passed for the earlier code revision, after updating Android SDK setup. The final UI and test changes passed [exact-commit CI](https://github.com/indipranisha/GhostKeys/actions/runs/47480768458).
- The instrumentation test verified bearer-token rejection, one connected sender, token rotation, receiver feature reporting, and arming persistence through a disconnect.
- With the GhostKeys input method selected and a multiline debug text field focused, a local forwarded test sent `A B\nC`. The field contained exactly `A B` then a line break then `C`, with the receiver reporting 5 acknowledged characters and 3 words. A corrected-key operation appended `D`, producing `A B\nCD`. The next sender connection still reported Armed; manual Disarm cleared it.
- Visual inspection of the Android 15 emulator screenshot confirmed the receiver token is masked on the main page. The final compact layout, controls, and status chips fit the emulator screen without overlap.

- Native [Android 12/API 31 and Android 16/API 36 emulator checks](https://github.com/indipranisha/GhostKeys/actions/runs/47540720528) passed on the 2.1.0 candidate. The same run assembled debug/release packages and passed lint.

## Open gates

- The local forwarded test bypassed an actual SSH server. End-to-end SSH authentication and forwarding on a physical Android phone remain unverified.
- Physical Android 12 and 16 phone tests remain open. Emulator coverage does not verify OEM input-method policies.
- Accessibility, TalkBack, large-font, dark-mode, low-memory, extended background lifecycle, battery, startup and latency measurements remain open.
- The production signing identity and signed upgrade test are not configured for this new receiver package.
- No stable release or tag should be published until the relevant gates in `RELEASE_WORKFLOW.md` pass.

## Test APK distribution preparation

The test APK is development-signed and installable on Android 12+. The earlier final 2.1.1 code passed API31/36 CI (run 47551123895). Documentation-only run 47558277468 hit Maven HTTP 429 rate limits in its emulator jobs rather than an app assertion failure. CI now builds the app and instrumentation APKs once and runs those exact APKs through Android's instrumentation runner on both emulators, eliminating repeat Gradle dependency resolution in device jobs. PHONE_TEST_INSTALL.md documents installation, keyboard permission, Termux SSH setup and physical-phone limitations.
