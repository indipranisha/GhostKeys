# GhostKeys Sender on iOS — complete instructions

Branch: `sender-ios` · Published application: **2.6.0** · Guide updated **10 December 2026**.

[All ten builds](BUILD_GUIDE.md) · [Published downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0) · [Website](https://ghostkeys.prateekdubey.in) · [Wiki](https://github.com/indipranisha/GhostKeys/wiki)

This guide describes the published build first. Candidate-only differences are clearly separated at the end. No GitHub installation token is required. Never share SSH passwords, Receiver tokens, QR images or private signing keys in an issue.

## Contents

- [Requirements](#requirements)
- [Install and launch](#install-and-launch)
- [Permissions and first run](#permissions-and-first-run)
- [Connection settings](#connection-settings)
- [Operate](#send-text-step-by-step)
- [Update and recovery](#update-restore-and-uninstall)
- [Troubleshooting](#connection-checks-and-troubleshooting)
- [Limits](#limits-and-safe-use)
- [Acceptance checklist](#first-run-acceptance-checklist)
- [Release changes and limits](#version-251-changes-and-verification-limits)

## Requirements

iOS 16+, a legitimately signed application, and—for source builds—a Mac with Xcode compatible with the project (validated with Xcode 26.6). The development IPA only works on its registered device before profile expiry. A simulator ZIP is not an iPhone installer. Keep the Sender foreground while sending.

## Install and launch

Use the [published 2.6.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0), not an installer for another role. The matching asset is `GhostKeys-2.6.0-sender-ios-development-signed.ipa`. Download `SHA256SUMS.txt` from the same release and compare the exact filename's SHA-256. On Mac/Linux use `shasum -a 256 FILE` or `sha256sum FILE`; on Windows use `Get-FileHash .\FILE -Algorithm SHA256`. A source ZIP, simulator ZIP, unsigned APK and signed device package are different things.

### Registered-device IPA

On a Mac with Xcode, extract the IPA with Archive Utility or `unzip`, connect and unlock the registered iPhone, then:

```sh
xcrun devicectl list devices
xcrun devicectl device install app --device YOUR_DEVICE_ID "Payload/GhostKeys Sender.app"
```

Enable Developer Mode in iPhone Settings if the OS requires it. If requested, trust your own development identity under Settings → General → VPN & Device Management. A different phone needs its own provisioning/signing. Update in place; do not delete the app to renew a profile.

### Build for your own phone

```sh
git clone --branch sender-ios --single-branch --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-sender-ios
cd ghostkeys-sender-ios
open GhostKeysSender.xcodeproj
```

Sign in to Xcode → Settings → Apple Accounts. For every app/extension target, select your own team under Signing & Capabilities and enable Automatic Signing. Select the connected phone and Build/Run. Receiver includes a keyboard extension that must also be signed. Use [simulator instructions](TEST_BUILD_INSTALL.md) for a simulator; the published Apple Silicon simulator archive is not a physical-device app.

### iOS signing expiry

A free Personal Team profile lasts **seven days from issuance**, not from download or install. Rebuilding may reuse an older valid profile. Verify the embedded app **and extension** expiry after renewal; effective validity cannot exceed the earliest required profile/certificate. Paid development profiles also expire; unlimited development signing is unavailable. App Store distribution uses a different distribution process and is not supplied by these test IPAs. See [published signed-package details](SIGNED_INSTALL.md) and [Apple's limits](https://developer.apple.com/help/account/basics/about-your-developer-account).

GitHub cannot extend an Apple profile and iOS cannot silently install a GitHub update. Locally renewed IPAs are separate test artifacts unless explicitly published. Editing the profile's plist or the phone's date is not a renewal procedure.

## Permissions and first run

Allow Local Network for LAN connections, Camera when using the native QR scanner, and the OS paste prompt when you deliberately paste. Keep Sender foreground/unlocked. Enter/verify the receiver SSH host key as this build requests; never paste a private key into a public-key field. Secrets use device-only Keychain.

## Connection settings

Use the Receiver's **reachable IPv4 address**. `192.168.1.50` below is an example, not a discovery result. Find the current address on the destination; VPN, guest Wi-Fi and mobile-hotspot isolation can prevent device-to-device access even on the same SSID.

| Setting | What it means |
|---|---|
| Receiver IP | SSH host: destination machine/Android phone, or the relay host for iOS |
| SSH Port | SSH listener: usually 22 on desktop, normally 8022 for Android built-in SSH; use its actual configured value |
| SSH Username/password | Account for that SSH service; independent of the Receiver token |
| Local Port | Sender-side loopback port, normally 8765 where shown; must be unused on the Sender |
| Receiver Port | Receiver HTTP endpoint on the SSH host's loopback interface, normally 8765; for iOS use the relay's sender port |
| Receiver token | Private application token; for iOS Sender connections use the relay's **sender token** |

The Sender normally manages its own SSH forward; do not start an extra manual `ssh -L` tunnel on the same Local Port. Use `127.0.0.1` as the Receiver IP only when deliberately connecting through a separately configured local forward (such as an ADB diagnostic), not as a substitute for the phone's Wi-Fi address.

Never open the loopback Receiver Port to the internet or enable unrestricted SSH forwarding as a workaround. SSH access must permit forwarding to that exact loopback destination. Desktop Receiver Settings describe the OS SSH port/account; they do not create OS accounts or change sshd's listening port.

Network QR v1 contains IPv4, SSH username and Receiver token. It contains **no password, private key or ports**. Enter the password privately and inspect both ports after scanning. Scanning fills a draft; Save applies it. Enter everything manually if scanning is unavailable. Desktop Senders use manual entry; mobile camera/scanner support is platform-dependent. Keep the QR private because it includes the token.

For iOS Receiver, the phone's HTTPS relay settings are a separate import, not this Network-sender QR format.

## Send text step by step

1. Complete the destination Receiver's own guide and keep both applications running. For iOS Receiver, start its trusted relay and selected keyboard first.
2. Open Sender Settings, enter the real connection values, then **Save**. Cancel retains the active settings. Choose Network mode; its underlying transport is SSH.
3. Connect with the Network oval/control. Verify the host fingerprint/key through the Receiver or trusted host terminal. Confirm Receiver availability, then use the Receiver oval to arm it.
4. Paste a short disposable sample containing repeated spaces and a newline. Cut, Copy, Paste, Select all, Undo, Redo and Clear operate on the editor; controls may be text buttons on desktop or accessible icons on mobile.
5. In **Timing**, set 1–800 WPM and the start countdown in milliseconds. In **Humanise**, set fixed/random character intervals, min/max pauses in milliseconds and corrected mistakes. Interval **0 disables pauses**. A zero countdown starts without a focus-switch delay.
6. In **Batch**, select Character or Batch. Published 2.6.0 accepts **2–128 characters**, default **16**. Humanise timing is applied at the receiver during Network batching, avoiding a round trip for every character. Humanise values are retained while its controls are read-only in Batch mode; switch to Character to edit them. Older receivers may negotiate a 64-character cap.
7. Focus the destination, then **Start/Resume**. Acknowledged highlighting follows completed input operations. **Pause** retains the current session position; **Start/Resume** continues it. **Stop** ends the send; compare the destination before starting again after an error.
8. Compare the exact destination sample, including spaces, Return and Unicode. Review acknowledged transfer statistics separately from editor word/character/space/sentence counts. When finished, Stop, Disarm and Disconnect.

Only confirmed operations should produce connected/armed status. Grey/unavailable cannot be armed from the Sender. Keep the receiver focused; editor changes are blocked while playback owns a snapshot. Do not continue sending into an unexpected target.

## Update, restore and uninstall

About checks/opens the GitHub release; iOS still requires a valid Apple-signed installation. Update the existing bundle in place through supported Xcode/device installation. Renew before the actual embedded profile expiry. Do not delete the app to renew signing; deleting it may reset preferences while some Keychain items survive. Use the app switcher to close the app; an iOS app cannot silently replace itself from GitHub or force-quit its process. Receiver users should switch keyboards/end remote input before removing it.

## Connection checks and troubleshooting

Check in this order: address → TCP/SSH port → host key → SSH login → loopback forward → Receiver token → arming → target input permission/focus. A successful SSH login alone does not prove Receiver availability.

From a desktop/SSH-capable terminal, substitute your real destination and account:

```sh
ssh -v -o ConnectTimeout=5 -p 22 your_user@192.168.1.50
```

For Android built-in SSH, substitute its app-created username and actual SSH port (normally 8022). For iOS Receiver, test the **relay host**, not the phone. Verify the destination host key through a separate trusted channel before accepting it; never disable host-key verification.

| Symptom | Check / recovery |
|---|---|
| No route / TCP timeout | Verify current IPv4, Wi-Fi segment, Local Network permission, VPN LAN rules and router/client isolation. Ping may work while application TCP is blocked, or be blocked while SSH works. |
| Connection refused | Start the intended SSH service and verify SSH Port; another port may be listening. |
| Banner exchange timeout | TCP opened but the SSH handshake did not finish. Confirm that port belongs to sshd and inspect its service/logs; changing the password is not the first fix. |
| Authentication failed | Verify the SSH account/password or supported key. Android app SSH is not Termux; Windows Hello PIN is not the SSH password. |
| Forwarding administratively prohibited | Permit only the required loopback destination; match Receiver Port and the server's forwarding policy. |
| Forwarding connect failed | Start the Receiver/listener on that loopback Receiver Port; on Android select GhostKeys Keyboard as well. |
| Address already in use / error 48 or 98 | Another process owns Sender Local Port. Close duplicate senders or choose another unused Local Port. Do not change the remote port just to free a local one. |
| Token rejected | Privately copy the current token, Save and reconnect. Token rotation invalidates the old token. |
| Connected but Receiver unavailable | Check Receiver process/keyboard selection, focus/input permission and, on iOS, the selected extension's HTTPS connection. |
| Text stopped / acknowledgement uncertain | Stop, compare the actual destination against acknowledged text, and explicitly start only from a verified position. Never blindly replay. |
| Wrong IP in QR / “Expected 4 octets” | Use a real IPv4 address; do not enter `-` or an IPv6 address into an IPv4 pairing field. Use the Receiver's pairing-IP override where provided. |
| Update checkout wrong role / local changes | Keep edits and editor text. Use this role's installer/source, not another role's checkout. Do not force-reset a checkout to make an updater run. |

Use the detailed error codes and plain messages in the Help/error guide; older peers may only provide a plain message. When reporting, include OS, role, version, mode, redacted message/code and steps. Exclude passwords, tokens, QR images, private keys and text you were sending.

## Limits and safe use

- Network mode injects OS input operations or uses the selected mobile input method. It is not a physical USB keyboard and cannot operate firmware/UEFI or all secure login/UAC/password surfaces. Your normal keyboard remains usable.
- Keep the intended field focused. Target autocorrection, smart punctuation, shortcuts or formatting can change received input. An acknowledgement confirms the input operation, not that the target app saved an identical document.
- Start with a disposable multiline sample containing repeated spaces; compare it exactly before sending important text. Do not use Return-delimited content in a shell/command prompt unless you intend those commands to execute.
- WPM uses five characters per word. Pauses, corrections, receiver work and network conditions add overhead. Displayed acknowledged-text rates are not SSH network-byte throughput or a guaranteed benchmark.
- Stop/Disarm cooperate with in-flight work. After a disconnect or uncertain acknowledgement, inspect the destination rather than resending automatically. Keep applications open and mobile devices foreground/unlocked as their platform requires.
- Optional app metrics are off by default and are separate from website analytics. Metrics, Help and named profile controls are included in 2.6.0, with event coverage documented per platform. No GitHub installation token is required.

## First-run acceptance checklist

- [ ] Correct role/OS package and valid checksum/signature; app launches from its icon/shortcut.
- [ ] Required permissions and SSH/relay service are ready; host key was verified.
- [ ] Connection indicators reflect actual connection and Receiver availability.
- [ ] Exact disposable text—including repeated spaces, Return and supported Unicode—matches.
- [ ] Pause/Resume retains position; Stop/Disarm interrupts; reconnect does not replay uncertain text.
- [ ] Credentials/preferences persist only as chosen; Cancel leaves the active settings unchanged.
- [ ] Minimize/restore or mobile background/foreground behavior is understood for this platform.
- [ ] Update/signing limitations and a safe recovery path are understood before real use.

This is a user checklist, not a claim that every physical OS/device combination has been certified. Consult the release verification records for executed native CI, physical checks, skips and distribution limits.

## Version 2.6.0 changes and verification limits

Version 2.6.0 includes the coordinated candidate changes. Its batch range is **2–128, default 16**; older humanised receivers negotiate the older 64-character cap. Named connection profiles, expanded Help/shortcuts/diagnostics, labeled preference switches, optional metrics and additional UI/installer fixes are included in 2.6.0. Do not expect an About update check to install unpublished changes with unchanged version metadata.

Preview/debug Android apps are separate test packages. The official 2.6.0 APKs use the original production certificate; locally built unsigned APKs must be signed before installation. iOS development IPAs have their own verified expiry; publishing does not extend their validity. The 2.6.0 release records specify executed checks, package signatures and remaining physical-platform limits.

## Candidate iOS Settings fix

The unpublished test build fixes Help and Privacy closing immediately. Open Settings → Help and privacy. For QR pairing, use the QR icon in the Settings toolbar. Scanned details remain a draft until Save. See [Settings regression checks](SETTINGS_UI_TESTING.md) for scope, repeatable tests and camera limitations. This is included in 2.6.0; see its release verification records.

## Candidate icon and QR connection fix

This unpublished iOS candidate includes compiled Home Screen icons and a high-resolution in-app logo. Sender QR import preserves its unsaved draft and existing password, ports and trusted host key. The scanned token is persisted exactly on Save. First-time SSH setup still requires the verified host public key; see [GK-HOSTKEY-1014](ERROR_CODES.md#gk-hostkey-1014--ios-ssh-trust). Missing login fields and malformed tokens now have separate diagnostics. These changes are included in 2.6.0.

## iOS hardware-validation coverage

Both installed iOS 2.5.1 apps were **hardware-tested within the following historical scope** on one iPhone 16 Pro reporting iOS 27.2.1:

| Role | Exact received text | Tested path |
| --- | --- | --- |
| iOS Sender | Character: 116 characters; Batch size 128: 153 characters | Installed Sender GUI → pinned Mac SSH over the USB developer IP network → installed Mac Receiver → native macOS text field |
| iOS Receiver | Character: 51 characters; Batch size 8: 27 additional / 78 cumulative | Installed Mac Sender engine → temporary restricted SSH fixture and relay → Wi-Fi HTTPS → actual iPhone keyboard preview |

Receiver Batch pause/resume, mistake correction, random pauses and disarmed rejection passed. Expected/received text, byte counts and hashes are in [the validation report](IOS_HARDWARE_VALIDATION_2.5.1.md). Temporary certificate trust, credentials, services and test helpers were removed, and the original Sender preferences restored.

This is not certification of all controls, third-party target apps, iPhone/iPad models or iOS versions. Physical QR-camera capture, accessibility/font scaling, long background/reconnect/soak testing, resource/battery profiling and update/rollback acceptance were not covered. Active Stop and stale-session replay rejection were not newly exercised in this run; the Mac Sender GUI Start button was not used for the Receiver direction. There was no new Cloudflare benchmark. Development IPAs remain registered-device, expiring builds; the Receiver still requires a trusted HTTPS relay, its selected custom keyboard and Full Access. The USB developer IP path was network transport, not USB HID. Other platforms' test status is unchanged.
