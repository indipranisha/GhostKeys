# GhostKeys — Android sender

GhostKeys - Send text over SSH. Watch it type.

Android 8.0 (API 26) or newer. This branch contains only the Android sender. Receiver branches: `receiver-macos`, `receiver-windows`, `receiver-linux`; desktop senders: `sender-linux`, `sender-windows`. The repository remains private.

## Install

Download the signed [GhostKeys-2.0.0-android.apk](https://github.com/indipranisha/GhostKeys/releases/download/v2.0.0/GhostKeys-2.0.0-android.apk) from the private GitHub release. Open it on Android and allow installation from your browser/file manager when prompted. No Python, Termux, native SSH package or runtime dependency download is needed. Android itself, network access, the desktop receiver and SSH server are prerequisites. Keep the APK signing identity unchanged for upgrades.

## Connect and type

1. Install and start the appropriate receiver on your computer. Enable its OS input permission and SSH server, and allow SSH TCP forwarding. Put the phone and receiver on a reachable network.
2. Open Settings on Android. Enter the receiver IPv4 address, SSH username/password (or import a private key), receiver token and matching ports. The local forwarding port binds only to `127.0.0.1` on the phone.
3. Connect and verify the SHA256 SSH host fingerprint against the receiver. Changed trusted keys are rejected. Arm the receiver, paste text, choose Timing/Humanise preferences and focus the destination app before the countdown finishes.
4. Start / Resume, Pause and Stop control the send. Pausing preserves the character cursor and remaining delay. Corrections and random pause positions use independent random streams. Tabs/control characters are rejected; spaces and normalized line breaks are sent as individual Space/Return operations.
5. Keep GhostKeys visible. The screen stays awake while sending; backgrounding/locking pauses playback. Return and tap Start / Resume after verifying the connection. Network loss stops uncertain input without automatic replay.

## Updates

Settings accepts an optional fine-grained GitHub token limited to **Contents: read** for `indipranisha/GhostKeys`. It is separate from SSH credentials and never sent to the receiver. Saved secrets/private keys are encrypted with an Android Keystore key; cloud backup is disabled. Vendor device-transfer behavior can vary; remembered secrets require the original Keystore key. Uncheck Remember to keep secrets only in memory.

Automatic checks run at startup, on connectivity availability and every six hours while the app process is alive. Offline/unauthorized checks are non-blocking and retry after a minute. About shows the result and an update dot appears only for a newer stable release containing the Android APK. About → Update downloads the release asset, checks GitHub's SHA256 digest, package name/version and the installed signing certificate, then requests Android's installer confirmation. Android may ask you to allow installation from GhostKeys. Updates never pull/execute Kotlin source or silently install APKs.

## Build and verify

Use JDK 17, Android SDK 36 and `./gradlew testDebugUnitTest lintDebug assembleRelease`. The Gradle wrapper pins its distribution checksum. GitHub Actions builds the unsigned release APK, runs tests, inventories bundled dependencies and runs native emulator checks on API 26, 35 and 36. Release signing is performed with the owner's protected persistent key outside Git. See `TEST_REPORT.md` for completed evidence and limits.

No direct USB HID mode, BIOS/UEFI input, arbitrary control keys, silent updates or guaranteed background/network timing is claimed. Typing speed is subject to acknowledgement latency and receiver processing. UI uses Linux sender colors, bundled Fluent action images, compact cards, 6dp tabs and 4dp buttons. Connect, Arm, Disarm and Disconnect share one compact row; clipboard actions use smaller icons, labels and padding while preserving Android touch targets. Visible action backgrounds fit their content with 2% padding per side; the requested captions and existing icons are reduced by 20% and 25%. Humanise and Settings inputs use 33.6dp minimum frames with labels above them, and grow with accessibility text scaling. System navigation uses dark controls on the light application background, including dialogs. Native Android system splash is retained, followed by the two-second logo zoom/fade. About identifies Progressive Prateek (@indipranisha) and the repository.


## Required permissions and first run

- **Install APK:** download the signed APK from this private repository using your authorized GitHub account. Android may ask you to allow installation for the browser/file manager used to open it. Respect organization/device installation policies and verify the package origin. No root, Termux, Accessibility service or receiver-side input permission is required on Android.
- **App updates:** About → Update uses Android’s installer. If prompted, allow **Install unknown apps → GhostKeys** and return to About to retry. Every installation still needs your system confirmation. Permission names/settings locations vary by Android vendor.
- **Network:** connect to a Wi-Fi/LAN that can reach the receiver’s SSH Port; allow network/local-network access if your OS/vendor prompts. This build targets API 36; [Android’s broad LAN permission requirement](https://developer.android.com/privacy-and-security/local-network-permission) applies to apps targeting API 37+, so that permission is not requested by this build. Guest Wi-Fi client isolation can prevent access even on the same SSID.
- **Secrets:** Remember encrypts SSH password/private key, receiver token and optional GitHub token using Android Keystore. Cloud backup is disabled. Vendor device-transfer behavior can vary, but saved secrets cannot be decrypted without the original Keystore key. Imported keys are read only from the file you explicitly select; broad storage access is not requested. No GitHub credential is bundled in the APK.
- **Receiver:** separately enable the receiver computer’s documented SSH/input permissions. The phone does not grant those remotely. Verify the SSH fingerprint before first trust.

## Known issues and resolutions

| Symptom / known limitation | Resolution |
| --- | --- |
| Backgrounding, locking or switching apps pauses typing | Keep GhostKeys visible. It holds the screen awake while sending. Return and explicitly Resume if the connection is still healthy. Unattended screen-off sending is not supported in this release. |
| Connection refused / forwarding rejected | Check the receiver IPv4/SSH Port and service, then start the receiver app and match Receiver Port. Ensure SSH TCP forwarding is allowed. |
| No connection on shared Wi-Fi | Check firewall, VPN routing and guest-network/client isolation. Use a reachable private LAN; sharing an SSID alone does not guarantee reachability. |
| Port in use / old sender still owns receiver | Disconnect the old sender or choose a free Local Port. One sender owns the receiver at a time. |
| Token invalid | Refresh/copy the token on the receiver, enter the new value in Settings and reconnect. |
| Multi-step SSH MFA / hardware-backed SSH agent required | This release supports password, a single password-style keyboard-interactive prompt, or imported private keys. Multi-step MFA and external SSH-agent/security-key integrations are not supported. |
| Host key changed | Verify the computer’s identity before replacing its trusted-host record. Reinstalling/clearing app data resets trust and saved settings; do not do this merely to bypass a warning. |
| Paste unavailable in background | Open GhostKeys and paste there. Android restricts background clipboard reads. |
| Android reclaims the background process / app is force-stopped | Unsent text and playback position are memory-only. Keep the source text elsewhere; reopen, reconnect and review the destination before a new send. Saved settings and remembered encrypted credentials remain. |
| Very large text or emoji/layout differences | Start with a small sample in an ordinary destination editor. Unicode support depends on the receiver OS/layout; tabs/control characters are rejected rather than silently expanded. |
| Actual speed lower than selected WPM | Round-trip acknowledgements, corrections and receiver input latency limit throughput. Use a low-latency network. |
| Network loss near a character | Inspect the destination before restarting. Live/paused playback shows the acknowledged highlight; after a connection failure, do not assume an exact restart point. The app never retries an uncertain key automatically. |
| No update dot / check unavailable | In Settings add a fine-grained GitHub token with Contents: read for this private repository. Check internet/repository access. A dot requires a newer stable release with a matching Android APK and SHA256 digest. |
| Android refuses an APK upgrade | Use the official APK with the same package/signing identity and a higher version code; a debug build cannot be upgraded using the release certificate. Device policy may require administrator approval. |
| APK checksum/signature mismatch | Installation is blocked. Retry from the official release and report the version; do not bypass verification. |
| Saved credentials unavailable after device restore/key invalidation | Re-enter Settings credentials and save again. Cloud backup is disabled; vendor device-transfer behavior can vary, and encrypted secrets cannot be recovered without the original Keystore key. |

The native Android system splash is retained. The app-controlled logo transition lasts two seconds; total cold-start time can be longer while Android starts the process. No physical USB HID, firmware input or silent installation is supported.

## Upgrade to 2.0.0

Install the official signed 2.0.0 APK over 1.3.1; **do not uninstall first**. The application ID and production certificate remain unchanged, preserving the encrypted profile and trusted SSH host. Android 8.0+ (API 26) remains supported. The separate upgrade harness verifies real production package upgrades and reconnection on API 26/35/36; final results and exact commits are attached to the stable release as verification.json.

This release publishes the compact connection/clipboard controls, Timing/Humanise tabs, compact settings/preference input frames and dark grey system navigation foreground. Visible action backgrounds fit their content with 2% padding per side, captions are 20% smaller and existing images 25% smaller. Android's minimum touch layout remains independent of the small background. Humanise option-row gaps are 70% smaller and Remember secrets text is 40% smaller. Input labels are outside their 33.6dp minimum frames so values can remain readable and accessibility text can grow.

Bundled Bouncy Castle is updated to 1.85.2 for published dependency advisories. Desktop 2.0.0 roles require Python 3.11+ with Tk, Pillow 13 and (senders) Paramiko 5.1+, which is the reason for the major version. The receiver wire protocol is unchanged: 1.3.1 peers remain compatible. Modern SSH signatures are required for desktop senders; upgrade a legacy RSA/SHA-1-only SSH server.

The previously verified 1.3.0 → 1.3.1 upgrade remains available in the older stable release. For an older installation, follow that verified path first, then install 2.0.0. Physical Android devices, every OEM policy and indefinite soak are outside the emulator acceptance matrix. The upgrade-check module is test tooling, not part of the production APK. The shared RELEASE_WORKFLOW.md defines release gates.
