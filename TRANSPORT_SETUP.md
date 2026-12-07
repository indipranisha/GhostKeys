# iOS receiver transport — test build

This build uses a Mac/Linux HTTPS relay. The sender connects through SSH to the relay's loopback receiver port. The iOS keyboard initiates an HTTPS connection to that relay while selected in a focused field. No SSH server or public listener runs on the iPhone. The companion app and keyboard do not read or upload the destination document. Only command replies and transfer counts return to the relay. The relay necessarily sees the text commands it forwards; use your own trusted machine.

## Start the relay on your Mac or Linux SSH host

Requirements: Python 3.11+, an existing secure SSH server allowing local TCP forwarding, and an HTTPS certificate/key for a hostname reachable from the phone. The certificate must be trusted by iOS, with its hostname matching the URL. There is no certificate-warning bypass. For a private lab, use your managed CA and provision its trust on the test device through the normal iOS certificate settings; never install an unknown CA. Keep the relay on your trusted LAN and restrict the HTTPS port with the host firewall. Do not expose this development relay directly to the internet.

Clone `receiver-ios` from the public GhostKeys repository. In that checkout:

```sh
umask 077
python3 -c 'import secrets,pathlib; pathlib.Path("sender.token").write_text(secrets.token_urlsafe(32)); pathlib.Path("keyboard.token").write_text(secrets.token_urlsafe(32))'
python3 relay/relay.py --cert /path/to/fullchain.pem --key /path/to/private-key.pem --token-file sender.token --keyboard-token-file keyboard.token
```

The two tokens **must be different**. Copy `sender.token` only into the sender's Receiver token setting. Copy `keyboard.token` only into the iOS receiver's relay settings. Never commit either token file or the TLS private key. The relay defaults to loopback port **8765** for the sender and HTTPS port **8766** for the keyboard. If a desktop receiver already uses 8765, stop it or choose another `--sender-port` and enter that port in the sender. `--keyboard-bind` can restrict the HTTPS listener to a particular local interface. Tokens stay in relay process memory and private files; queued text is not saved or logged. Restart the relay with new token files to rotate credentials and reconnect both peers.

## Configure the iPhone or simulator

1. Install the app through Xcode with your Apple signing team, or install the supplied simulator `.app` in Xcode's iOS Simulator. A simulator package cannot be installed on a physical iPhone.
2. In Settings → General → Keyboard → Keyboards → Add New Keyboard, choose GhostKeys Receiver. Open its keyboard entry and enable **Allow Full Access**. This is required by Apple's keyboard network sandbox. The app cannot grant it automatically.
3. In the GhostKeys Receiver app, enter the HTTPS relay URL, for example `https://your-relay-hostname:8766`, and the **keyboard token**. Tap **Check relay access** while the app is in the foreground and approve iOS Local Network access if prompted. Wait for the verified message, then tap **Copy relay settings**. The clipboard item is local-only and expires after two minutes; other software with clipboard permission could read it during that interval.
4. Focus a supported target text field, select GhostKeys Keyboard using the globe key, tap **Paste relay**, accept iOS's paste prompt if requested, then tap the **Network** oval. Wait for “Relay connected”. Configuration remains only in keyboard memory; repeat this import after iOS recreates the extension. Nothing connects automatically.
5. Configure any existing GhostKeys Network sender with the **relay machine's SSH address**, SSH username/password or key, receiver port 8765 (or your chosen sender port), and **sender token**. Verify the SSH host fingerprint. Connect, Arm, focus the iOS destination and start sending.
6. Tap the Network oval again to stop remote input. Switching keyboards or leaving the field ends the typing session. Arming remains in extension-process memory until Disarm or process exit; controller recreation does not itself clear it. An unavailable keyboard rejects sending. On any acknowledgement error, inspect the destination before reconnecting; no unacknowledged character is automatically replayed.

## Limits

- Core physical iPhone Character/Batch typing and connection tests have passed. See IOS_HARDWARE_TESTING.md for coverage and remaining limits; signed packages remain restricted development builds.
- iOS secure fields and apps that prohibit third-party keyboards cannot use this receiver. It cannot type into firmware or arbitrary system controls.
- A reply acknowledges the `textDocumentProxy` operation, not persistence by the destination app. Host autocorrection and app-specific formatting can transform input. Space and Return use the keyboard proxy's space/newline operations.
- Keep device clocks synchronized: commands expire after three seconds. The sender waits up to four seconds for an acknowledgement. Network failures require review, not blind resend.
- Polling, battery consumption, high-WPM performance and long-duration/OEM behaviour are not certified. The keyboard must be visible; iOS may terminate its process at any time.
- Both tokens, TLS certificate trust and SSH credentials are independent. An HTTPS failure is not an SSH password error. If the keyboard has just been recreated, wait five seconds for the previous keyboard lease to expire before enabling Remote. A “busy” error may indicate another active request or keyboard; stop both ends and reconnect.

[Apple keyboard network access requirements](https://developer.apple.com/documentation/uikit/configuring-open-access-for-a-custom-keyboard).

Apple requires the Local Network description in the containing app and notes that an extension in the background may be denied until its containing app requests permission. The foreground relay check addresses that setup requirement: [Apple TN3179](https://developer.apple.com/documentation/technotes/tn3179-understanding-local-network-privacy).
