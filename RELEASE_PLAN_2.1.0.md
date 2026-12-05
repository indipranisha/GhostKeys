# GhostKeys 2.1.0 release plan

This plan applies the gates in [RELEASE_WORKFLOW.md](RELEASE_WORKFLOW.md). The published stable release is 2.0.1. Version 2.1.0 is a local candidate; no stable tag should be created until every included role builds and passes its required tests.

| Role | Current evidence | Required release work |
| --- | --- | --- |
| macOS receiver | Local 2.1.0 candidate; 73 native tests passed, 5 skipped | Live high-density UI and typing checks, role CI, package/update verification |
| Android sender | API 31 candidate built; JVM tests, instrumentation compilation, lint, release assembly and APK signature check passed | Android 12 device pairing/typing, signed upgrade and exact-commit role CI |
| Linux and Windows senders/receivers | 2.1.0 candidate work branches exist | Sync shared controls/assets, native role tests, installers, CI and documentation |
| macOS sender | New separate-role launcher installed on the Mac; 84 Python tests passed with 3 skips | Live SSH/Keychain and menu-bar UI check after Mac unlock, exact dependency matrix and role CI |
| Android receiver | Isolated `work/receiver-android-2.1.0` candidate pushed; local debug/release assembly, lint, instrumentation, API 35 emulator Space/Return typing, UI screenshot, and [exact-commit CI](https://github.com/indipranisha/GhostKeys/actions/runs/47480768458) passed | Verify external phone SSH server interoperability, Android 12 and 16 device behavior, accessibility and signed upgrade |
| iOS sender | Isolated `work/sender-ios-2.1.0` candidate pushed; Xcode 26.6 simulator build, install, launch, and visual check passed | Real SSH/receiver interoperability, physical iPhone testing, accessibility, strict concurrency and signed iOS build |
| iOS receiver | User selected a custom keyboard extension for supported focused fields | Implement and test on an iPhone. Apple requires Full Access for keyboard network use; an iOS SSH server/forward is not provided by the OS, so secure receiver transport must be established before claiming SSH interoperability. |

Cross-role gates: align version 2.1.0 and protocol compatibility; perform secret/dependency checks; verify role-specific installation and update; attach hashes and build evidence; publish a stable tag and GitHub release only after mandatory checks pass. Xcode 26.6 is installed and its command-line build works, but no Apple signing identity is installed. The Mac GUI is unlocked; installed sender visual and live typing checks remain pending. The Android receiver uses the owner-selected external SSH server architecture. The iOS receiver uses the owner-selected keyboard extension scope, with network transport and on-device validation still open. No published role branch or stable tag has been advanced from 2.0.1.
