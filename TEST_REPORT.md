# GhostKeys 2.1.0 local test — receiver-macos verification coverage

The Mac receiver updater now reads an isolated snapshot of the official role branch, preserving the active source checkout and refusing an older remote version. Focused updater/check tests passed (13 tests). After the receiver status-oval and icon changes, the full native suite passed 73 tests with 5 platform/permission skips on macOS Python 3.13. A live sender/Accessibility typing check on the user's Mac remains separate from automated validation.

The subsequent local icon refinement replaces Mac receiver action artwork with pinned Lucide SVG-derived 28 px images and renders Network/Receiver ovals with larger, antialiased endcaps. The full native suite passed 73 tests with 5 platform/permission skips on macOS Python 3.13 after this change. The generated icon sheet was visually inspected; live high-density display inspection and hardware typing are still pending.

Release acceptance runs the native role suite on Python 3.11 (the new support floor) and Python 3.13, with syntax and dependency consistency checks. Coverage includes protocol/ownership, manual arming, intended transfer counts, clipboard/settings, tray restore, launcher lifecycle/fallback, geometry/contrast and updater rollback as applicable to this role. Platform/permission skips are explicit and are not physical input tests.

The new updater regression rejects Python 3.10 before Git or installation changes and preserves configuration/token files. Installers enforce the same floor and reject an existing old virtual environment before copying runtime files. Pillow 13 and, for senders, Paramiko 5.1 replace dependency versions with published advisories. Existing runtime tests are reused as the baseline; fresh native matrices validate the changed dependency set and final release commit.

Use the stable release's `verification.json`, `TEST_REPORT.md` and `security-report.json` for exact final commits/trees, counts, skips, CI results, audit snapshots and artifacts. The shared RELEASE_WORKFLOW.md defines publication gates. README and INSTALLATION.md cover installation, OS permissions, Python/SSH migration and known-issue resolutions.

These are developer acceptance/regression checks, not a participant study, physical all-hardware certification or an unlimited soak guarantee. No physical USB HID, firmware/UEFI or secure-desktop input is provided. The receiver wire protocol and saved configuration/credential-store identities are unchanged from 1.3.1.
