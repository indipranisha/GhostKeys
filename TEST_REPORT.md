# 0.15.0 verification report

Status: release verification in progress; no stable tag has been published yet.

## Scope and acceptance checks

- Functional: exact spaces/Returns; typing speed validation; random/fixed pauses; pause/resume; corrected mistakes/Backspace; authentication/ownership; remote Arm/Disarm; persistent arming; receiver-port rebinding/collision rollback; config/secret separation; Git updater/rollback.
- Stability: repeated sessions, disconnect expiry, stale state revisions, reconnect cleanup ordering, graceful Quit and Tk callback cleanup. This is a bounded regression suite, not a long-duration endurance claim.
- UI/UX: rendered compact windows, labels/icons, visible controls, Timing/Mistakes tabs, Settings, About-only Update, clipboard actions/shortcuts and context-menu bindings.
- Usability: developer task walkthrough of launch → configure → connect → arm → paste → start/pause/resume → disarm → quit, plus desktop launch with paths containing spaces. No participant-based usability study was performed.
- Native platform checks: hosted CI on each role's target OS; isolated Linux X11 typing, Windows INPUT ABI and Windows shortcut launch; Mac application-link launch and local isolated Mac typing/Backspace and tray smoke tests.

## Fixes found during verification

- Old connection cleanup could race a new connection: fresh connection identities and a cleanup gate now isolate them.
- A delayed heartbeat could overwrite a newer arming acknowledgement: monotonically versioned state now rejects stale updates.
- Pending Tk callbacks could survive window teardown: scheduled polling is cancelled on Quit.
- Mac application wrapper omitted command-line arguments: launcher now preserves quoted arguments.
- Launcher tests needed canonical temporary paths on macOS; fixtures now normalize them.

## Limits

Hosted native GUI checks cannot prove every physical desktop, keyboard layout, macOS permission state or Windows target application's input policy. Windows secure/elevated desktops and Linux Wayland are outside the supported receiver scope. Installer package/driver changes and long-duration operation require target-machine acceptance. Configurations and permissions are not automatically broadened by a release tag.

## Results

Local functional/UI suites and rendered Mac UI review completed; native CI is pending. This section will be replaced with exact run links and results before stable tagging.
