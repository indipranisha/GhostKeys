# Changelog

## Unreleased

- Keep compact Connect, Arm, Disarm and Disconnect actions in one row on Android.
- Reduce clipboard button padding, labels and icon sizes while retaining Android touch targets.
- Check narrow-phone toolbar alignment, unclipped labels and all six editing actions in native UI tests.
- Verified the 320dp layout on Android 8, 15 and 16: five unit tests and eight native checks per emulator passed ([CI](https://github.com/indipranisha/GhostKeys/actions/runs/46498165752)).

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
