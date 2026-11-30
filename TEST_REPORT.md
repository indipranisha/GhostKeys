# GhostKeys 1.3.0 verification

The release adds the separately packaged Android sender, automatic stable-update discovery and a logo-only startup animation. Desktop source is kept on its existing five role branches. The release verification.json pins the final source commits, trees and exact native workflow runs; documentation-only follow-ups do not change application behavior.

## Desktop acceptance

Native regression suites cover authenticated receiver ownership, manual-only arming, token rotation/disconnect, exact Space/Return and Backspace operations, transfer totals, connection expiry, SSH failures without unsafe retries, clipboard/settings controls, status tags, tray restore, launchers, updater rollback, image lifecycle, button contrast, rounded tabs and keyboard navigation.

New release discovery is tested against a local Git fixture whose official private origin is redirected to an isolated test remote. Only newer stable global SemVer tags are accepted, incompatible role metadata is rejected, and checking does not change the source commit or installed VERSION. Checks execute off the UI thread and never install updates automatically.

Native splash tests require a borderless window to finish and reveal the usable main window. Linux additionally starts an isolated picom compositor and exercises XShape masking; unsupported transparency is tested from an initially withdrawn main window. This exposed and corrected an X11 realization race and a missing main-window reveal in the fallback. Receiver geometry checks wait for splash completion before measuring controls.

## Completed runtime checkpoints

| Role | Commit | Native run | Test result |
| --- | --- | --- | --- |
| sender-linux | [863bde7](https://github.com/indipranisha/GhostKeys/commit/863bde724a22ffc671e794d1779f0047be7867cf) | [Workflow](https://github.com/indipranisha/GhostKeys/actions/runs/46424436141) | Ran 80 tests in 15.866s; OK (skipped=4) |
| sender-windows | [17e3af4](https://github.com/indipranisha/GhostKeys/commit/17e3af44cb466d7322aeb7c148e46d3a8ad4bb3f) | [Workflow](https://github.com/indipranisha/GhostKeys/actions/runs/46424446873) | Ran 79 tests in 29.452s; OK (skipped=3) |
| receiver-macos | [373362e](https://github.com/indipranisha/GhostKeys/commit/373362e324fbd68c120d687087cb524eb560a0e9) | [Workflow](https://github.com/indipranisha/GhostKeys/actions/runs/46425578459) | Ran 63 tests in 104.880s; OK (skipped=5) |
| receiver-linux | [f287834](https://github.com/indipranisha/GhostKeys/commit/f287834b46ef31679e46175831e65e741e03261c) | [Workflow](https://github.com/indipranisha/GhostKeys/actions/runs/46424467593) | Ran 64 tests in 16.539s; OK (skipped=6) |
| receiver-windows | [056281c](https://github.com/indipranisha/GhostKeys/commit/056281cf1ec8b2c8c25ceb9e11612838d27dbb6d) | [Workflow](https://github.com/indipranisha/GhostKeys/actions/runs/46424479706) | Ran 63 tests in 36.071s; OK (skipped=4) |

Local Mac verification also passed 63 tests with five platform/permission skips; targeted splash and receiver-control checks passed. The Mac receiver installation was refreshed without restarting a user receiver, changing its token or injecting text.

## Scope and limits

Platform-specific skips are recorded in the run logs; a skip is not a successful physical input test on that platform. Automated GUI walkthroughs and developer visual checks are not a participant usability study, a physical all-device matrix or an unlimited soak. macOS still needs Accessibility, Linux receiver needs an authorized X11 session, and Windows receiver needs an unlocked interactive desktop. No physical USB HID, firmware/UEFI or secure-desktop input is claimed.

Android's own branch records build/lint, runtime dependency inventory, emulator API 26/35/36, encrypted storage, clipboard/UI and real OpenSSH/protocol evidence. Its signed APK must match its verified unsigned application entries and persistent release certificate before publication. Android background sending is intentionally paused; native installer confirmation remains required.
