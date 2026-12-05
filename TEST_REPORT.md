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
