# Changelog

## 2.0.0 — Stable

- Clear stale text-field focus before opening Settings/About or switching preference tabs; make installer acceptance own its foreground activity.
- Update bundled Bouncy Castle from 1.83 to 1.85.2 to address published component advisories.
- Align all six roles at 2.0.0. Desktop security updates require Python 3.11+, Pillow 13 and modern Paramiko 5.1 SSH signatures; Android API 26 support, wire protocol, app ID, signing identity and saved profile format are unchanged.
- Verify the exact final source commit and a real signed production 1.3.1 → 2.0.0 package upgrade before stable publication.
- Include RELEASE_WORKFLOW.md, migration guidance and exact release/audit evidence.

- Use dark system navigation controls on a light background in the app and its dialogs.
- Reduce the requested action text by 20% and icon height by 25%, with 2% horizontal padding per side and content-sized visible buttons.
- Reduce Timing/Humanise text by 20% and keep their 6dp corners; tabs remain text-only.
- Use 33.6dp minimum input frames (40% below 56dp) for Humanise and Settings, with external labels and room to grow for accessibility fonts.
- Reduce the gap between the two Humanise option rows by 70% and Remember secrets text by 40%.
- Verified the refined controls, editable compact inputs and system-navigation contrast on Android 8, 15 and 16: five unit tests and eight native checks per emulator passed ([CI](https://github.com/indipranisha/GhostKeys/actions/runs/46589844778)).

- Keep compact Connect, Arm, Disarm and Disconnect actions in one row on Android.
- Reduce clipboard button padding, labels and icon sizes while retaining Android touch targets.
- Check narrow-phone toolbar alignment, unclipped labels and all six editing actions in native UI tests.
- Previous compact-toolbar verification: Android 8, 15 and 16, five unit tests and eight native checks per emulator passed ([CI](https://github.com/indipranisha/GhostKeys/actions/runs/46498165752)).

## 1.3.1

- Preserve the Remember secrets choice, including migration of memory-only 1.3.0 profiles.
- Save valid typing preferences independently of encrypted credentials.
- Retain connection settings when remembered credentials cannot be decrypted.
- Add native update download/signature/installer checks and a separate signed-upgrade test harness.


## 1.3.0

- Introduce native Android sender in its own branch with packaged SSH/crypto libraries and Linux-inspired GhostKeys UI.
- Support desktop receiver protocol, corrected typing, independent random pauses, pause/resume, live text counts/highlights and transfer status.
- Keep long pasted text inside a bounded, scrollable editor so controls stay reachable.
- Preserve Android system splash and add centered logo zoom/fade transition.
- Check private GitHub releases automatically, show About update dot, validate APK identity and use the system installer.
