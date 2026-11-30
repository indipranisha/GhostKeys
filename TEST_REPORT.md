# GhostKeys 1.3.0 Android verification

## Build and packaged runtime

The native Kotlin/Compose sender targets SDK 36 and supports API 26+. JDK 17, Gradle 8.13, AGP 8.13.0 and pinned dependency versions build the APK. Runtime SSH, crypto, HTTP, UI libraries, Fluent images and license notices are bundled; Python, Termux and external SSH packages are not required on the phone.

The release verification.json identifies the exact source commit, tree and workflow run for every role. The locally signed APK must have identical application ZIP entries to that run's unsigned release APK before publication. Google's apksig validates the APK for the supported API 26+ range; v1/v2/v3 signing is enabled; the release workflow independently checks the certificate using apksigner. The persistent private signing key remains outside Git and CI.

All four packaged native ABIs are present (arm64-v8a, armeabi-v7a, x86 and x86_64). ELF load segments and uncompressed APK native-library offsets are aligned to 16 KB.

## Completed Android gate

**PASS** — [run 46439521986](https://github.com/indipranisha/GhostKeys/actions/runs/46439521986), commit `d9124cb052dc08edce9acdb589d5f031121dd811`, source tree `4d46e2f8426c7712b675edacf599338435f5f17d`. Build, lint (zero errors), five JVM tests, two native tests each on API 26/35/36, and exact receiver operation verification all pass. Native sender/Settings/About screenshots were reviewed on all three API levels. Android's temporary system clipboard overlay may appear in captures; it is an OS element.

APK: **11231239 bytes**, SHA256 `03f00c16816a02acc20e4df1c3fc7a00244332277d35984df99200d322600890`. Certificate SHA256: `418c3e9186b55f3122cc559bdaa4d0610f65cd020a061987e0345625557441c3`.

## Automated acceptance

Five JVM tests cover exact spaces/newline normalization, Unicode counts, independent mistake/pause random streams, pause/resume without cursor advancement, no retry after an uncertain acknowledgement, and timing/port/stable-version validation. Lint completes with zero errors. Its nonfatal warnings concern bitmap resource placement, dependency/plugin upgrade suggestions, unused icon resources, target/API guidance, backup guidance and KTX style suggestions.

Native device checks run on API 26, 35 and 36, with animations enabled. Two instrumentation tests per emulator cover:
- Native launch and text entry; dynamic counts; Select all / Copy / Clear / Paste; About open/close; Settings/Cancel.
- Android Keystore encrypted-secret round trip and bundled Ed25519 crypto.
- Real OpenSSH password and encrypted-private-key authentication, first host fingerprint approval, trusted reconnect and changed-key rejection.
- A real SSH loopback tunnel to the Python Linux receiver protocol, authenticated Arm/Disarm, session ownership, corrected input, heartbeat and transfer totals.
- Exact backend operations: wrong letter, Backspace, corrected letter, two separate spaces, ordinary text, Return and emoji.

The authentication/session/input protocol implementations match across the three tested desktop receiver branches; the Android SSH integration uses the Linux implementation, while each OS backend has its own native regression suite.

The receiver input backend is deliberately isolated for these tests and records operations without typing into the CI desktop or the owner's computer. Screenshots of sender, Settings and About are collected from native app renders for layout review.

## Desktop companion verification

All five role suites pass on their native OS runners, including transparent-launcher fallback, Linux X11/compositor paths, automatic stable-tag discovery, existing connection controls, tray/clipboard/status behavior and installer/updater regressions. Platform-specific skips remain explicit in the CI logs.

| Role | Tested commit | Native run | Tests / skips |
| --- | --- | --- | --- |
| sender-linux | `b2592cbb04ee01de8edf66c75b12539ab30bf33b` | [46428877013](https://github.com/indipranisha/GhostKeys/actions/runs/46428877013) | Ran 80 tests in 15.164s OK (skipped=4) |
| sender-windows | `01b67095d93dcfd3e4a8504e0f30554985772fc3` | [46428888488](https://github.com/indipranisha/GhostKeys/actions/runs/46428888488) | Ran 79 tests in 35.344s OK (skipped=3) |
| receiver-macos | `f1a1b3ca0e808f8039fc7755952dfe5c6d72643a` | [46428897892](https://github.com/indipranisha/GhostKeys/actions/runs/46428897892) | Ran 63 tests in 109.938s OK (skipped=5) |
| receiver-linux | `02905037ca38da6e37b70aa679302c46c690e0e6` | [46428909620](https://github.com/indipranisha/GhostKeys/actions/runs/46428909620) | Ran 64 tests in 16.327s OK (skipped=6) |
| receiver-windows | `29a03d1cab25648983f01f4788e670480c22fb2c` | [46428921814](https://github.com/indipranisha/GhostKeys/actions/runs/46428921814) | Ran 63 tests in 36.664s OK (skipped=4) |

## Scope and known limits

These are developer acceptance and regression checks, not a participant usability study, physical-device certification or unlimited stability/soak guarantee. Android emulator runs do not prove every vendor/keyboard/network combination. The physical phone installation prompt, a future higher-version signed APK upgrade and private GitHub authentication with the owner's live token have not been exercised end to end; download/digest/package/certificate checks and the system-installer handoff are implemented and reviewed.

Android playback pauses on background/lock, with unsent text and cursor held only in process memory. Process reclamation loses that unsent state. Round-trip latency limits effective WPM; secure login/firmware input, multi-step SSH MFA, external SSH agents and physical USB HID are unsupported. Vendor transfer mechanisms can vary; remembered secrets still require the original Android Keystore key. See README permissions and known-issue resolutions.

Development verification caught and fixed an HTTP/1.0 forwarding connection reuse failure without adding unsafe key retries, a native-dialog test synchronization race, screenshot loss from test APK cleanup, and disposable-runner apt/disk-space failures. No release signing key, owner token, password or unsent text is included in the APK, source archives or test reports.
