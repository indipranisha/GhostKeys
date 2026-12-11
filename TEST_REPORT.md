# Android receiver 2.2.2 refinement review build

**Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

Eight JVM tests pass. API35 full suite with screenshots: nine passed, one opt-in physical test skipped (24.406s). Final targeted UI/QR/snapshot tests: three passed at default size (6.072s) and 320dp / 130% font scale (6.070s). QR privacy and five-key legacy sender compatibility were checked by decoding the generated and displayed bitmap. Actual camera scanning on another physical sender has not been newly tested. Hosted Receiver API31/36 and Sender API31/35/36 gates all passed. Both signed apps were updated on the physical phone and installed app labels plus Wi-Fi typing were verified. See UI_REDESIGN.md for exact coverage, the one fixture-download rerun and remaining camera-scan/long-duration limits.

## Previous UI evidence

# Android receiver 2.2.1 UI review build

Reuses the Mac receiver design. See [UI redesign, screenshots and current validation](UI_REDESIGN.md). This is not a new stable release; stable 2.2.0 remains published. Runtime protocol, forwarding, host-key and credential-storage code are unchanged. UI/lifecycle changes receive fresh tests.

## Previous stable evidence

# Built-in SSH — Android receiver 2.2.0 stable

Status: regular Android receiver stable promotion. Other platform binaries remain unchanged.

The user confirmed successful normal Wi-Fi connection with the built-in SSH Preview after setting its Receiver Port to 8766. This is user-reported acceptance, distinct from automated physical authentication/token tests. Stable uses the same validated application code, regular package ID and default Receiver Port 8765. Promotion changes documentation only; relevant existing test evidence is reused. API35 emulator upgrade verification passed: the owner-signed regular 2.1.2 APK was upgraded in place to the regular 2.2.0 APK, preserving the generated private token and a custom Receiver Port (18765). No Preview package was needed. Stable update discovery verification is recorded in the release verification asset.

## Current verification (2026-12-06)

- JVM tests: six passed (password verifier, abuse limits, independent SSH client forwarding restrictions, existing update selection).
- Android Lint and debug/release APK builds: passed locally, Java 17 / SDK 36.
- API 35 emulator: real Android Keystore SSH handshake, password authentication, restricted forwarding, HTTP token verification, exact keyboard spaces/Return and focus invalidation; foreground lifecycle, notification Stop/restart, settings Cancel and secret persistence checks.
- API 35 instrumentation: six passed, one opt-in physical fixture skipped; final local run 21.672 seconds.
- Physical Samsung SM-M356B / Android 17 API 37: owner-signed isolated release preview installed with explicit approval; notifications and Local Network permissions granted only to the preview. Independent Paramiko client reached the preview over Wi-Fi (192.168.1.5:18022), verified its Keystore host fingerprint and authenticated in 0.90 seconds. Wrong receiver token rejected; authenticated connect/heartbeat reported 2.2.0. Other ports/hosts, session channel and remote forwarding denied. Fixture stopped its service and restored preview settings; test harness uninstalled. Original GhostKeys IME remained selected. No physical keystrokes were sent. No SSH credentials were logged.
- Added runtime dependency OSV query: no known advisory matches returned at assessment time; not a security certification.
- Signed APK size: 1,350,370 bytes (about 1.29 MiB), versus 697,791 bytes for the prior signed 2.1.2 candidate: +652,579 bytes for the embedded server. No CPU/RAM/battery or sustained throughput baseline was measured.
- No load, battery-drain, OEM background longevity or prolonged wireless reliability measurements yet. GitHub Actions run [47631183906](https://github.com/indipranisha/GhostKeys/actions/runs/47631183906) passed build/unit/Lint and API 31 / API 36 device jobs: each device suite executed six successful tests and skipped only the opt-in physical fixture. Physical Wi-Fi validation exercised the signed local build from implementation commit a7150e5. Its ZIP contents match the CI preview APK except for generated VCS provenance metadata; the CI APK was subsequently installed on the phone. Both have the same owner signature; no production receiver/Termux configuration was changed.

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

## 2.3.1 version-only validation

No receiver runtime logic changed. The version/build metadata advanced to 2.3.1 / 2003001. Release compilation, existing JVM tests and Android Lint passed locally; the APK retains the 2.3.0 signing certificate. Prior applicable protocol/emulator results remain separate from final-head CI.

### 2.3.1 CI harness corrections

The full emulator matrix exposed test isolation and asynchronous timing assumptions. Sender credential fixtures now clear their profile after the test; background Batch pause waits for the receiver acknowledgment rather than assuming 250 ms. Receiver foreground-notification validation waits for Android’s asynchronous publication. Assertions and security checks remain enabled; application runtime logic is unchanged by these harness corrections. Final CI results are attached to the release as `CI_VERIFICATION.json`.

## 2.4.0 standardization validation

JVM unit tests, lint and debug/release builds passed locally. The new Receiver rate sampler has independent acknowledged-counter/reset tests. Native device/SSH suites run in CI; no fresh physical Bluetooth acceptance is claimed.

Current README/installation/index links, role manifests, version metadata and shell/Python syntax were checked. Source-only secret scanning passed. Final CI, source commits and package digests are attached to the 2.4.0 release. No general public iOS installation or signed/notarized offline desktop package is claimed. Full battery/performance/accessibility and fresh all-platform hardware matrices were not run for this UI/documentation pass.
