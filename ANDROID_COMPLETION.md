# Android receiver completion — 2.1.2

The app and protocol now report BuildConfig.VERSION_NAME instead of a stale hardcoded version. KeyboardInputTest exercises the real selected keyboard, focused debug editor and production loopback HTTP listener: repeated Space, Return, wrong-letter/backspace correction, acknowledged counts, and rejected input after focus ends. ReceiverProtocolTest verifies authentication, single-sender ownership, token refresh and persistent arming. The debug-only destination is excluded from release builds.

Local Android 15/API 35 instrumentation: 3 tests passed, including a main-screen system-bar inset check. Hosted API 31/36 checks run against the final application commit. Lint and debug/release compilation are mandatory. The release APK is signed outside Git using the verified owner key; future production updates retain that certificate and package name. Debug-signed test installations cannot upgrade to a different signer; uninstalling them removes their token/settings. Keep sender credentials unchanged and configure the new receiver token after reinstalling.

This receiver still requires a separately installed SSH server on the same Android phone. No public listener, root requirement or silent permission grant is introduced. Physical-phone battery restrictions, SSH-service behaviour and Bluetooth hardware acceptance remain unverified by emulator tests. This is not a promise of universal phone compatibility.

The receiver now checks public GitHub release metadata on foreground entry, throttled to six hours with bounded network timeouts and offline retry. About gains a notification dot and browser-based download/check action. Two unit tests verify newer stable role-specific asset selection and rejection of untrusted/missing-digest/invalid versions. No secrets enter update requests; no APK is silently installed.

A visual review found the header underlapping Android 15 status bars. Explicit edge-to-edge system/IME/cutout insets now protect the scroll content; the UI instrumentation asserts top and bottom safe padding.

The first Android 16 focus-close regression failed: onFinishInput alone was insufficient for every keyboard lifecycle transition. The receiver now also invalidates the active editor revision when the input view finishes, the service unbinds, or the IME window hides. Arming remains unchanged. The test waits for actual Activity destruction before asserting rejection. The local three-test suite passed after the fix; hosted checks are rerun on the corrected commit.
