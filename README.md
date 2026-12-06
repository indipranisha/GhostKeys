# GhostKeys — Android sender

**[Download and install GhostKeys](DOWNLOADS.md)**

Sent text remotely. Effortlessly!

**Android sender 2.3.0** targets Android 12+ (API 31–36). It supports Network (SSH), Android Bluetooth HID where the phone permits the profile, QR settings import, up to 800 WPM, acknowledged transfer counters and secure saved credentials. Bluetooth success still depends on the phone and paired host; emulator tests cannot certify physical radio behaviour.

The production signing key has been located and its certificate verified against the published 2.0.1 sender. The official 2.3.0 package preserves the original application ID and signing certificate; install it over the existing app without uninstalling. Separately labelled preview APKs retain their own package and settings and do not migrate automatically. Official publication requires the real signed-upgrade gates on API 31/35/36.

GhostKeys is public and open source under [Apache 2.0](LICENSE). Preserve attribution in [NOTICE](NOTICE). No GitHub access token is needed to install or check public updates. See [downloads](DOWNLOADS.md), [installation](HOW_TO_INSTALL.md), [signing](SIGNING.md) and [test results](TEST_REPORT.md).

## Android Sender redesign

Version **2.1.0 candidate** implements the Screen 2 redesign and Android 12+ support floor. It uses the same Network plug/unplug symbols as the Mac receiver. See [implementation and QA results](REDESIGN_QA.md). The published 2.0.1 APK is the previous stable baseline. Debug APKs use a development certificate and cannot upgrade the official production installation.

## Install or update

In the installed 2.0.0 app, open **About → Check updates → Update**, then confirm Android’s installer prompt. The installed 2.0.0 updater may still require a GitHub token because of its earlier private-repository implementation. The repository itself is now public. The new stable release contains `GhostKeys-2.0.1-android.apk` signed by the same production certificate. Open it on Android and allow installation from your browser/file manager when prompted. No Python, Termux, native SSH package or runtime dependency download is needed. Android itself, network access, the desktop receiver and SSH server are prerequisites. Keep the APK signing identity unchanged for upgrades.

## Connect and type

1. Install and start the appropriate receiver on your computer. Enable its OS input permission and SSH server, and allow SSH TCP forwarding. Put the phone and receiver on a reachable network.
2. Open Settings on Android. Enter the receiver IPv4 address, SSH username/password (or import a private key), receiver token and matching ports. The local forwarding port binds only to `127.0.0.1` on the phone.
3. Connect and verify the SHA256 SSH host fingerprint against the receiver. Changed trusted keys are rejected. Arm the receiver, paste text, choose Timing/Humanise preferences and focus the destination app before the countdown finishes.
4. Start / Resume, Pause and Stop control the send. Pausing preserves the character cursor and remaining delay. Corrections and random pause positions use independent random streams. Tabs/control characters are rejected; spaces and normalized line breaks are sent as individual Space/Return operations.
5. Keep GhostKeys visible. The screen stays awake while sending; backgrounding/locking pauses playback. Return and tap Start / Resume after verifying the connection. Network loss stops uncertain input without automatic replay.

## Updates

The unreleased source checks public GitHub Releases without a GitHub token. Installed 2.0.0/2.0.1 builds may still require their older token setting until upgraded. The new source retires that obsolete stored token and keeps SSH secrets and host trust. Saved secrets/private keys are encrypted with an Android Keystore key; cloud backup is disabled. Vendor device-transfer behavior can vary; remembered secrets require the original Keystore key. Uncheck Remember to keep secrets only in memory.

Automatic checks run at startup, on connectivity availability and every six hours while the app process is alive. Offline/unauthorized checks are non-blocking and retry after a minute. About shows the result and an update dot appears only for a newer stable release containing the Android APK. About → Update downloads the release asset, checks GitHub's SHA256 digest, package name/version and the installed signing certificate, then requests Android's installer confirmation. Android may ask you to allow installation from GhostKeys. Updates never pull/execute Kotlin source or silently install APKs.

## Build and verify

Use JDK 17, Android SDK 36 and `./gradlew testDebugUnitTest lintDebug assembleRelease`. The Gradle wrapper pins its distribution checksum. GitHub Actions builds the unsigned release APK, runs tests, inventories bundled dependencies and runs native emulator checks on API 31, 35 and 36. Release signing is performed with the owner's protected persistent key outside Git. See `TEST_REPORT.md` for completed evidence and limits.

No direct USB HID mode, BIOS/UEFI input, arbitrary control keys, silent updates or guaranteed background/network timing is claimed. Typing speed is subject to acknowledgement latency and receiver processing.

## Sender design and accessibility

The Sender uses Material 3 Compose with the GhostKeys palette: brand accent `#1A9E8F`, page `#F0F4F3`, white cards, 0.5dp `#E0E0E0` borders, 14dp corners/padding and 10dp card gaps. Equal status chips expose the full SSH/receiver status to accessibility services and display both labels and state captions. Four equal connection buttons preserve their original dynamic enablement and handlers.

The attached outline-icon toolbar and editor share one 8dp outline with no seam border. All editing actions retain 48dp touch targets and accessible names. On narrow phones, groups wrap into two rows rather than hiding actions or shrinking hit areas. The 11sp word/Unicode character count occupies its own bottom-right row inside the editor, outside the editable/live-highlight viewport. Counts are cached by text value, avoiding rescans on transfer-only updates.

Timing and Humanise are mutually exclusive **views**, not mutually exclusive typing behaviours. Both groups of saved settings continue to apply together. Timing fields share an equal-width row; all Sender numeric fields use numeric input, 8dp corners and grow with text scaling. The original defaults, validation, incomplete-edit handling and saved values remain unchanged. The screen scrolls with keyboard/safe-area insets and caps its readable width at 840dp. The existing app is light-themed; this change preserves that behaviour rather than introducing a separate dark theme. Settings retains its previous style. A targeted Sender cleanup fix ensures Stop restores the non-sending UI even when its coroutine is cancelled; timing, cursor/ACK handling and transmitted data are unchanged.

Accessibility adjustments: white small captions use `#148476` fills (4.57:1 contrast) while the exact brand teal remains the accent. Counter text uses `#767676` (4.54:1 on white) and unavailable/secondary text is darkened from the suggested pale greys. Disabled icons use approximately 50% opacity while captions remain readable. No new runtime library or animation was added. Selected Tabler outline paths are bundled as small native vectors with MIT attribution.

About retains the existing logo, tagline, developer, repository and update controls and adds [Developer on LinkedIn](https://www.linkedin.com/in/progressiveprateek/), using the owner-supplied URL. It opens through a browsable HTTPS intent and gives a native message if no browser/LinkedIn handler exists or device policy blocks it. No app credentials or extra data accompany the intent. About content scrolls when required by large fonts or a small window.

See `REDESIGN_QA.md` for actual local test results, before/after evidence, measurements and limits. Figma was unnecessary because the supplied values could be implemented directly using native Compose components.


## Required permissions and first run

- **Install APK:** download the signed APK from the public [GitHub Releases](https://github.com/indipranisha/GhostKeys/releases) page. Android may ask you to allow installation for the browser/file manager used to open it. Respect organization/device installation policies and verify the package origin. No root, Termux, Accessibility service or receiver-side input permission is required on Android.
- **App updates:** About → Update uses Android’s installer. If prompted, allow **Install unknown apps → GhostKeys** and return to About to retry. Every installation still needs your system confirmation. Permission names/settings locations vary by Android vendor.
- **Network:** connect to a Wi-Fi/LAN that can reach the receiver’s SSH Port; allow network/local-network access if your OS/vendor prompts. This build targets API 36; [Android’s broad LAN permission requirement](https://developer.android.com/privacy-and-security/local-network-permission) applies to apps targeting API 37+, so that permission is not requested by this build. Guest Wi-Fi client isolation can prevent access even on the same SSID.
- **Secrets:** Remember encrypts SSH password/private key, receiver token using Android Keystore. Cloud backup is disabled. Vendor device-transfer behavior can vary, but saved secrets cannot be decrypted without the original Keystore key. Imported keys are read only from the file you explicitly select; broad storage access is not requested. No GitHub credential is bundled in the APK.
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
| No update dot / check unavailable | Check internet and public GitHub Releases access. For the old 2.0.0 updater, download the official signed APK manually from public Releases and install it over the existing app; no GitHub token is needed. A dot requires a newer stable release with a matching Android APK and SHA256 digest. |
| Android refuses an APK upgrade | Use the official APK with the same package/signing identity and a higher version code; a debug build cannot be upgraded using the release certificate. Device policy may require administrator approval. |
| APK checksum/signature mismatch | Installation is blocked. Retry from the official release and report the version; do not bypass verification. |
| Saved credentials unavailable after device restore/key invalidation | Re-enter Settings credentials and save again. Cloud backup is disabled; vendor device-transfer behavior can vary, and encrypted secrets cannot be recovered without the original Keystore key. |

The native Android system splash is retained. The app-controlled logo transition lasts two seconds; total cold-start time can be longer while Android starts the process. No physical USB HID, firmware input or silent installation is supported.

## Historical published 2.0.0 baseline (previous UI)

Install the official signed 2.3.0 APK over 2.0.1 without uninstalling. Existing encrypted credentials and trusted hosts are checked by real signed-upgrade tests on API 31/35/36. Android 12+ is required. Keep the original app when testing the separate preview package.

This release publishes the compact connection/clipboard controls, Timing/Humanise tabs, compact settings/preference input frames and dark grey system navigation foreground. Visible action backgrounds fit their content with 2% padding per side, captions are 20% smaller and existing images 25% smaller. Android's minimum touch layout remains independent of the small background. Humanise option-row gaps are 70% smaller and Remember secrets text is 40% smaller. Input labels are outside their 33.6dp minimum frames so values can remain readable and accessibility text can grow.

Bundled Bouncy Castle is updated to 1.85.2 for published dependency advisories. Desktop 2.0.0 roles require Python 3.11+ with Tk, Pillow 13 and (senders) Paramiko 5.1+, which is the reason for the major version. The receiver wire protocol is unchanged: 1.3.1 peers remain compatible. Modern SSH signatures are required for desktop senders; upgrade a legacy RSA/SHA-1-only SSH server.

The previously verified 1.3.0 → 1.3.1 upgrade remains available in the older stable release. For an older installation, follow that verified path first, then install 2.0.0. Physical Android devices, every OEM policy and indefinite soak are outside the emulator acceptance matrix. The upgrade-check module is test tooling, not part of the production APK. The shared RELEASE_WORKFLOW.md defines release gates.

## Unreleased Network and Bluetooth modes

Network (SSH) is the default and uses the receiver app, token and verified host key. In Android Settings, switch modes with the Wi-Fi and Bluetooth icons. The selected icon reflects the active mode; a denied Bluetooth permission leaves Network selected. In Network settings, scan a receiver QR or enter details manually. Scanning changes only the draft IP, SSH username and token. A different destination requires its own SSH credentials; saved credentials for an earlier destination remain encrypted until explicitly selected. Save commits the draft; close/back discards it. A fixed two-line test flow asks you to focus a harmless receiver editor before sending.

Bluetooth mode uses Android's HID Device profile with a computer already paired in Android settings. Grant Nearby devices permission, choose the paired host, and keep GhostKeys visible; Android unregisters HID apps when they leave the foreground. It sends US keyboard key events only. Unicode or unsupported text is rejected before typing. The target computer need not run GhostKeys Receiver for Bluetooth mode, and Bluetooth cannot confirm that text appeared in an editor or apply the receiver's focus guard. Stopping, backgrounding or switching mode stops playback; reconnecting never resumes it automatically. The Bluetooth mode is a beta until a physical phone and intended host have been tested.

Error notices at the top of the Android sender disappear after two seconds. The connection summary stays visible after the notice closes.

Live editor counts: spaces count literal U+0020 spaces; sentences count runs of `.`, `!`, `?`, `。`, `！`, or `？` followed by whitespace or the end of text. SSH transfer rates show receiver-acknowledged UTF-8 B/s, characters/s and words/s. Bluetooth reports key events as submitted, not acknowledged text. The configured limit is 800 WPM; actual typing rate depends on transport and device processing.

The test-only Previous versions control has been removed from About. Android normally blocks direct downgrades; use a verified newer update if a rollback build is published later.

## Documentation

[All guides](DOCUMENTATION.md) · [Install](HOW_TO_INSTALL.md) · [Use](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md)

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).

[Installed Sender/Receiver application names](APP_NAMING.md).

## 2.3.0 naming review build

The regular installed app label is now **GhostKeys Sender**, with the same package ID and saved settings. Isolated testing flavor is **GhostKeys Sender Preview**. The published stable Sender remains 2.3.0 until a new release is explicitly published; this source review build does not claim a new stable release.

## Humanised batching across platforms

Character/Batch mode, 2–64 character jobs, receiver-side timing and retained read-only Humanise settings are described in [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). Update both endpoints to negotiate `humanised_batch_v2`; older Character connections remain supported. [iOS Sender and Receiver remain hardware untested](IOS_HARDWARE_TESTING.md).

Build evidence and limitations: [BATCH_BUILD_REPORT.md](BATCH_BUILD_REPORT.md).

[Release 2.3.0: installation, changes and validation limits](RELEASE_2.3.0.md).
