# 0.16.0 verification report

Release: **0.16.0**. The stable GitHub release is published only after successful CI for every tagged role commit; it contains immutable verification-run links.

## Scope and acceptance checks

- Functional: exact spaces/Returns; typing speed validation; random/fixed pauses; pause/resume; corrected mistakes/Backspace; authentication/ownership; remote Arm/Disarm; persistent arming; receiver-port rebinding/collision rollback; config/secret separation; Git updater/rollback.
- Stability: repeated sessions, disconnect expiry, stale state revisions, reconnect cleanup ordering, graceful Quit and Tk callback cleanup. This is a bounded regression suite, not a long-duration endurance claim.
- UI/UX: rendered compact windows, labels/icons, visible controls, Timing/Mistakes tabs, Settings, About-only Update, clipboard actions/shortcuts and context-menu bindings.
- Usability: developer task walkthrough of launch → configure → connect → arm → paste → start/pause/resume → disarm → quit, plus desktop launch with paths containing spaces. No participant-based usability study was performed.
- Native platform checks: hosted CI on each role's target OS; isolated Linux X11 typing, Windows INPUT ABI, isolated input (when the runner can foreground the test window), and Windows shortcut launch; Mac application-link launch and local isolated Mac typing/Backspace and tray smoke tests.

## Fixes found during verification

- Old connection cleanup could race a new connection: fresh connection identities and a cleanup gate now isolate them.
- A delayed heartbeat could overwrite a newer arming acknowledgement: monotonically versioned state now rejects stale updates.
- Pending Tk callbacks could survive window teardown: scheduled polling is cancelled on Quit.
- Mac application wrapper omitted command-line arguments: launcher now preserves quoted arguments.
- Launcher tests needed canonical temporary paths on macOS; fixtures now normalize them.

## Limits

Hosted native GUI checks cannot prove every physical desktop, keyboard layout, macOS permission state or Windows target application's input policy. Windows secure/elevated desktops and Linux Wayland are outside the supported receiver scope. Installer package/driver changes and long-duration operation require target-machine acceptance. Configurations and permissions are not automatically broadened by a release tag.

## Results and CI evidence

The local Mac development run passed the functional/UI suites and task walkthroughs. A complete isolated local test also passed verified SSH forwarding → token authentication → remote Arm → native Mac Space/Return/Backspace and typo correction → pause/resume → persistent arming → remote Disarm. Rendered default windows and About/Settings dialogs were reviewed; text labels remain alongside bundled icons. Mac desktop application links were launched through Launch Services with no terminal, including paths/arguments containing spaces.

The first hosted checks passed Linux sender, Linux receiver (including real X11 typing/Backspace), and Mac receiver/application-link tests. Windows native shortcuts and app checks passed, but the cross-platform Linux-launcher fixture incorrectly compared escaped Windows path text. The test now checks parsed command arguments, and complete suites are rerun before release. Native platform conditions are reported as skips rather than claimed as passes.

Current per-role run status (the stable GitHub release lists immutable run URLs for its exact commits):

| Role | CI |
|---|---|
| sender-linux | [![verification](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml/badge.svg?branch=sender-linux)](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml?query=branch%3Asender-linux) |
| sender-windows | [![verification](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml/badge.svg?branch=sender-windows)](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml?query=branch%3Asender-windows) |
| receiver-macos | [![verification](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml/badge.svg?branch=receiver-macos)](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml?query=branch%3Areceiver-macos) |
| receiver-linux | [![verification](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml/badge.svg?branch=receiver-linux)](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml?query=branch%3Areceiver-linux) |
| receiver-windows | [![verification](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml/badge.svg?branch=receiver-windows)](https://github.com/indipranisha/ssh-hid-keyboard/actions/workflows/verify.yml?query=branch%3Areceiver-windows) |

UI/UX usability checks were developer task-based checks, not an external participant study. Repeated-session tests exercise 30 sessions per receiver suite; they do not establish days of unattended uptime. OS package/driver installers and target-application-specific behavior still require acceptance on the destination machine.

## 0.16.0 acceptance additions

Native tray Show restoration, unsupported-tray fallback, per-role single-instance restore IPC, Unicode-aware live highlighting, header Quit placement and GhostKeys launcher/logo migration are covered by regression and native UI checks. Exact CI results are linked from the release after verification.
