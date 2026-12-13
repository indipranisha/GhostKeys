# GhostKeys Receiver on Android — complete instructions

Branch: `receiver-android` · Published application: **2.6.0** · Guide updated **10 December 2026**.

[All ten builds](BUILD_GUIDE.md) · [Published downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0) · [Website](https://ghostkeys.prateekdubey.in) · [Wiki](https://github.com/indipranisha/GhostKeys/wiki)

This guide describes the published build first. Candidate-only differences are clearly separated at the end. No GitHub installation token is required. Never share SSH passwords, Receiver tokens, QR images or private signing keys in an issue.

## Contents

- [Requirements](#requirements)
- [Install and launch](#install-and-launch)
- [Permissions and first run](#permissions-and-first-run)
- [Connection settings](#connection-settings)
- [Operate](#receive-text-step-by-step)
- [Update and recovery](#update-restore-and-uninstall)
- [Troubleshooting](#connection-checks-and-troubleshooting)
- [Limits](#limits-and-safe-use)
- [Acceptance checklist](#first-run-acceptance-checklist)
- [Release changes and limits](#version-251-changes-and-verification-limits)

## Requirements

Android 12+ (API 31 or newer). The APK contains its application runtime and SSH dependencies; no Python, Java runtime installation or Termux is required. Enable/select GhostKeys Keyboard for target input. Built-in SSH uses an app-created login; no root or Accessibility Service is required.

## Install and launch

Use the [published 2.6.0 release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0), not an installer for another role. The matching asset is `GhostKeys-2.6.0-android-receiver.apk`. Download `SHA256SUMS.txt` from the same release and compare the exact filename's SHA-256. On Mac/Linux use `shasum -a 256 FILE` or `sha256sum FILE`; on Windows use `Get-FileHash .\FILE -Algorithm SHA256`. A source ZIP, simulator ZIP, unsigned APK and signed device package are different things.

1. Open the matching signed APK with your browser/file manager. Allow **that installer source** to install apps if prompted, then approve Install/Update.
2. Open **GhostKeys Receiver**. Installing over the same official package/signature normally retains app settings. A Preview is a separate app; do not assume its credentials move into the regular package.
3. A signature mismatch needs a correctly signed update. Do not uninstall the stable app just to bypass it: app data/Keystore material can be lost.

### Build from source

```sh
git clone --branch receiver-android --single-branch --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-receiver-android
cd ghostkeys-receiver-android
./gradlew testDebugUnitTest lintDebug assembleDebug assembleRelease
```

Use JDK 17 and Android SDK 36 with the Build Tools selected by the pinned Gradle plugin. `assembleDebug` produces a debug-signed test APK. `assembleRelease` produces an unsigned release APK until the correct signing key is applied; it cannot update the official stable package with a different key. Keep signing keys/passwords outside Git. The app is launched from its icon, not a terminal.

## Permissions and first run

1. Open Settings → **SSH account settings**. Choose an app-specific username and a private **12–256-character password**; there is no default password. Normally use SSH port 8022, different from Receiver Port 8765. Save, then start the Built-in SSH oval.
2. Allow notifications for the foreground service and Local Network access if requested. Stop the SSH service before changing its login or port.
3. In system Keyboard settings, enable GhostKeys Keyboard. In a disposable target field, select it using the input-method selector. Enabling it without selecting it is insufficient.
4. Keep that supported field focused. The app's built-in SSH can be running while keyboard input is unavailable. Back/closing the Activity may leave the explicit foreground SSH service running; use its Stop control or explicit Quit when finished.

No Termux account, root or Accessibility Service is required. Android usernames such as a Termux `u0_a...` account are not the built-in GhostKeys login. The stored password is a salted verifier, so it cannot be revealed as plaintext; replace it through SSH account settings if forgotten.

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

## Receive text step by step

1. Start this Receiver in the target user's supported desktop/session or select its mobile keyboard as described above. Verify SSH availability (the relay host for iOS).
2. Obtain the current IPv4, actual SSH/Receiver ports, SSH account and private Receiver token. For iOS use the separate relay **sender token** for the Sender; the phone/keyboard uses its keyboard token.
3. Share the token or supported Network pairing QR privately. A QR is not a passwordless login: the Sender still needs its SSH authentication separately. Desktop/Android token Refresh invalidates old tokens; stop active sends and reconnect with the new token. iOS relay rotation is managed on the relay host.
4. Configure and Save the Sender. Confirm its host key before trusting the connection. A Receiver accepts a Sender connection; its Network control disconnects a current peer rather than initiating a connection.
5. Open a blank disposable target field and arm using the Receiver oval or the connected Sender's control. Verify actual availability; app/keyboard permission and target focus are still required.
6. Send a short multiline sample with repeated spaces. Compare it exactly. Watch the Receiver/keyboard status and acknowledged statistics where the platform exposes them. Sender device/OS/version is reported metadata, not an independently verified identity.
7. Pause/Stop from the Sender or Disarm to interrupt input. End with Disarm and Disconnect; explicitly stop Android's SSH service if it should no longer listen. Arming is not an SSH connection and can remain armed while no Sender is connected, until manual Disarm/process exit or an explicitly configured supported idle policy.

For iOS, keep GhostKeys Keyboard selected and visible. Switching keyboards/leaving the field can end the typing session. If the extension is recreated, reimport its relay settings. For desktop receivers, minimize only when a working tray/menu-bar Restore action is available; otherwise use the taskbar/Dock/app shortcut.

## Update, restore and uninstall

Use About → Update or download the matching official signed APK. Android requires normal install-source and installer confirmation; a different signature cannot update the app. Preview and production packages/settings are separate. Stop and disconnect before upgrading. Do not uninstall just to resolve networking or a signing mismatch. Uninstalling can remove app data/Keystore material; Receiver users should stop its service and switch keyboards before removal.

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

## iOS hardware-validation coverage

Both installed iOS 2.5.1 apps were **hardware-tested within the following historical scope** on one iPhone 16 Pro reporting iOS 27.2.1:

| Role | Exact received text | Tested path |
| --- | --- | --- |
| iOS Sender | Character: 116 characters; Batch size 128: 153 characters | Installed Sender GUI → pinned Mac SSH over the USB developer IP network → installed Mac Receiver → native macOS text field |
| iOS Receiver | Character: 51 characters; Batch size 8: 27 additional / 78 cumulative | Installed Mac Sender engine → temporary restricted SSH fixture and relay → Wi-Fi HTTPS → actual iPhone keyboard preview |

Receiver Batch pause/resume, mistake correction, random pauses and disarmed rejection passed. Expected/received text, byte counts and hashes are in [the validation report](IOS_HARDWARE_VALIDATION_2.5.1.md). Temporary certificate trust, credentials, services and test helpers were removed, and the original Sender preferences restored.

This is not certification of all controls, third-party target apps, iPhone/iPad models or iOS versions. Physical QR-camera capture, accessibility/font scaling, long background/reconnect/soak testing, resource/battery profiling and update/rollback acceptance were not covered. Active Stop and stale-session replay rejection were not newly exercised in this run; the Mac Sender GUI Start button was not used for the Receiver direction. There was no new Cloudflare benchmark. Development IPAs remain registered-device, expiring builds; the Receiver still requires a trusted HTTPS relay, its selected custom keyboard and Full Access. The USB developer IP path was network transport, not USB HID. Other platforms' test status is unchanged.
