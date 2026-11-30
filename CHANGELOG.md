# Changelog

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
