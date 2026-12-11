# Android sender 2.1.2 completion

**Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

Official production signing is restored. The documented owner key was present locally and its certificate matches the published 2.0.1 APK. The earlier statement that this key was unavailable was incorrect. No private key or signing password is uploaded or embedded in source/APK.

The official package retains `dev.ghostkeys.sender` and the existing certificate. Install 2.1.2 over 2.0.1 without uninstalling. Preview packages remain separate, with separate settings.

[Source/lint/unit/debug/release and API 31/35/36 checks passed](https://github.com/indipranisha/GhostKeys/actions/runs/47614756580). [Signed-upgrade acceptance passed on API 31/35/36](https://github.com/indipranisha/GhostKeys/actions/runs/47614756577). The real previous APK saves encrypted fixture credentials and a trusted SSH host, then the signed non-debuggable replacement reconnects through OpenSSH without re-entering secrets or approving the host again. No text is injected by this upgrade test. The harness supports both legacy text controls and current Network accessibility controls.

An early API 31 job failed during dependency download with Maven Central HTTP 429. A later attempt reached the launcher before the updated UI became available. The harness now waits for the protected package-replaced broadcast and records Android runtime diagnostics; the workflow reuses the exact source-gated harness APKs to avoid redundant Maven downloads. Final signed-upgrade gates passed without relaxing credential, host-trust or reconnect assertions. An intermediate candidate was correctly rejected when its embedded source-provenance metadata differed from the final CI build. The exact final CI artifact was signed again; no integrity check was weakened. APK certificate, version/package, digest, 16 KB ZIP alignment and non-signature contents against exact CI output were verified. Public update discovery can offer the official APK in stable Releases; Android still requires installation confirmation.

Physical Bluetooth pairing/host behaviour and phone-specific battery, network and performance acceptance remain limited to documented hardware evidence. QR scanning may need compatible Google Play services and its scanner module. Manual settings are available. No new battery/throughput benchmarks are claimed. Runtime architecture and Android 12+ floor remain unchanged. Current source security scan passed; published keys are public certificate fingerprints only.

## Earlier evidence

# GhostKeys — Android verification coverage

## Android Sender 2.1.0 candidate

The [exact-source GitHub Actions run](https://github.com/indipranisha/GhostKeys/actions/runs/47539565802) passed JVM tests, lint, debug/release assembly, instrumentation package assembly, and device tests on Android 12/API 31, Android 15/API 35 and Android 16/API 36 emulators. The release APK from this source gate is unsigned. Existing Bluetooth HID behavior cannot be certified on an emulator; physical pairing and repeated-session testing remain open. The production signing key used for prior official APKs is not available in this workspace, so an in-app upgrade artifact has not been published. Do not install a debug APK over the official app.

See [REDESIGN_QA.md](REDESIGN_QA.md) for the UI and resource assessment. This branch remains a candidate until signed upgrade and applicable physical-device gates pass.

## Historical published 2.0.0 verification

The stable release verification.json pins the exact final Android source commit, build artifact, six role gates and production signed-upgrade matrix. The signed APK must match every non-signature application entry of the unsigned build from the successful source CI run, retain the production certificate and preserve all ABI native-library 16KB alignments.

## Acceptance coverage

- Five JVM tests: exact spaces/newlines, Unicode counts, independent random pauses/mistakes, cursor-safe pause/resume, uncertain-ACK no-replay, input and stable-version validation.
- Eight native checks per API 26/35/36: launch, all six clipboard actions/counts, single About/Settings, Save/Cancel, editable compact Humanise fields, navigation contrast, memory-only preference, Keystore round trip and packaged crypto.
- Native preference migration and credential-recovery cases; private release discovery/auth, checksum/size/package/version/certificate rejection, cleanup, valid staging and native Install/Cancel confirmation (cancelled).
- Real OpenSSH password/encrypted Ed25519-key authentication, host approval/trusted reconnect/changed-key rejection and isolated receiver protocol/Backspace/Space/Return/emoji operations.
- Real signed production 1.3.1 → 2.0.0 upgrades: encrypted fixture profile and trusted host saved by the old non-debuggable APK, actual package-manager upgrade, then reconnect without credential re-entry or a new trust prompt. No OS input is generated.

The compact UI baseline passed source run 46589844778 before version/dependency advancement. Fresh release CI validates the new 2.0.0 metadata and Bouncy Castle 1.85.2; reuse of the earlier UI review does not substitute for these gates. See the release's attached TEST_REPORT.md, verification.json and security-report.json for completed results, exact SHAs and current advisory snapshots. RELEASE_WORKFLOW.md defines publication rules.

Physical phones, every OEM policy, a live owner's GitHub token, participant usability studies and indefinite soak are outside this matrix. Test credentials are isolated fixtures. Typing pauses on background/lock; unsent text remains memory-only; uncertain input is not replayed. End users still confirm installation and grant the receiver's documented permissions.

## 2.3.1 credential validation

JVM tests and Android Lint passed; the Release APK built. A real Compose Settings workflow passed on the API 35 emulator: change the destination and username to `hid`, clear/re-enter an identical fixture password, Save successfully, then change destination again without entering credentials and verify Save is rejected while active settings remain unchanged. Five pure policy regressions cover same-value entry, inherited credentials, destination binding, SSH port changes and unchanged destinations. No personal password is used in these fixtures. The APK uses the same signing certificate as 2.3.0.

### 2.3.1 CI harness corrections

The full emulator matrix exposed test isolation and asynchronous timing assumptions. Sender credential fixtures now clear their profile after the test; background Batch pause waits for the receiver acknowledgment rather than assuming 250 ms. Receiver foreground-notification validation waits for Android’s asynchronous publication. Assertions and security checks remain enabled; application runtime logic is unchanged by these harness corrections. Final CI results are attached to the release as `CI_VERIFICATION.json`.

All 14 Sender instrumentation tests passed in the API 31, 35 and 36 second matrix runs. The post-run checker still expected the former 13-test count and incorrectly failed the job; its exact expected count is now updated to include the new credential regression. The same required network-event verification follows this check.

## 2.4.0 standardization validation

JVM unit tests, lint and debug/release builds passed locally. The new Receiver rate sampler has independent acknowledged-counter/reset tests. Native device/SSH suites run in CI; no fresh physical Bluetooth acceptance is claimed.

Current README/installation/index links, role manifests, version metadata and shell/Python syntax were checked. Source-only secret scanning passed. Final CI, source commits and package digests are attached to the 2.4.0 release. No general public iOS installation or signed/notarized offline desktop package is claimed. Full battery/performance/accessibility and fresh all-platform hardware matrices were not run for this UI/documentation pass.
