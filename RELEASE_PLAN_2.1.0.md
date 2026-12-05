# GhostKeys 2.1.0 release plan

This plan applies the gates in [RELEASE_WORKFLOW.md](RELEASE_WORKFLOW.md). The published stable release is 2.0.1. Version 2.1.0 is a local candidate; no stable tag should be created until every included role builds and passes its required tests.

| Role | Current evidence | Required release work |
| --- | --- | --- |
| macOS receiver | Local 2.1.0 candidate; 73 native tests passed, 5 skipped | Live high-density UI and typing checks, role CI, package/update verification |
| Android sender | API 31 candidate built; JVM tests, instrumentation compilation, lint, release assembly and APK signature check passed | Android 12 device pairing/typing, signed upgrade and exact-commit role CI |
| Linux and Windows senders/receivers | 2.1.0 candidate work branches exist | Sync shared controls/assets, native role tests, installers, CI and documentation |
| macOS sender | New separate-role launcher installed on the Mac; 84 Python tests passed with 3 skips | Live SSH/Keychain and menu-bar UI check after Mac unlock, exact dependency matrix and role CI |
| Android receiver | New role under development | Implement user-enabled input method, receiver listener, pairing and security; emulator/device tests |
| iOS sender | New role under development | Implement network sender, secure credentials, UI and signed iOS build/device tests |
| iOS receiver | Requires product scope confirmation | A user-enabled keyboard extension can insert into supported focused text fields; ordinary iOS apps cannot inject system-wide keyboard events. Requires on-device validation. |

Cross-role gates: align version 2.1.0 and protocol compatibility; perform secret/dependency checks; verify role-specific installation and update; attach hashes and build evidence; publish a stable tag and GitHub release only after mandatory checks pass. The current Mac lacks full Xcode, an iPhone SDK, and a signing identity, so iOS build/signing verification is unavailable here until that environment is provided. The Mac GUI was locked during the installed sender's visual check; automated Tk tests passed but visual and live typing checks remain pending. Android receiver SSH-service architecture and iOS receiver's keyboard-extension scope require owner decisions.
