# Built-in SSH receiver setup

## Create the login

Open GhostKeys Receiver → **Settings → SSH account settings**. Username is an app-specific label (default `ghostkeys`), not the phone's OS/root/Termux user. Set a strong password (12–256 characters), confirm it and select an SSH port from 1024–65535. The SSH and Receiver ports must differ. Save commits the draft; Cancel preserves the old profile. Leave both password boxes blank to keep the current password. The app never shows or recovers a saved password.

Use your regular phone keyboard or paste to enter these settings, then switch back to GhostKeys for receiving text. Stop SSH before changing its account or port. Changing the local Receiver Port also requires stopping the keyboard listener, as in the earlier receiver.

## Start and connect

Tap **Start SSH** from the visible receiver app. Allow notifications and Local Network permission if requested. The service uses Android's connected-device foreground mode with an ongoing notification and Stop action. No Termux, root, Accessibility service, boot receiver or background auto-start is required. No wakelock or battery exemption is silently enabled.

Sender settings:

| Field | Regular stable receiver | Isolated preview |
|---|---|---|
| Receiver IP | Phone's Wi-Fi IPv4 address | Same phone IP |
| SSH Port | Your configured port, default 8022 | Choose a free port, e.g. 8023 |
| SSH username/password | Set in this app | Set in Preview app separately |
| Receiver Port | Default 8765 | Default 8766 |
| Receiver token | Copy privately from this app | Copy from Preview app |

Use a trusted regular Wi-Fi router. No router port forwarding is needed. Tap **Copy host-key fingerprint** and compare it with the sender's first-connection prompt. The key survives signed updates, but app uninstall/data deletion removes the app's identity. A new identity must be verified; never turn off host-key checking to suppress a warning.

Enable/select **GhostKeys Receiver** (or **GhostKeys Receiver Preview**) in Android input-method settings, arm the receiver and focus a supported text field. The SSH service keeps the loopback API available while running, even if the keyboard is not selected; input itself still requires that keyboard and a focused editor. No text is typed merely by connecting SSH.

## Restrictions

Password authentication only. No shell, terminal, commands, SCP, SFTP, agent/X11 forwarding, remote forwarding or generic SOCKS proxy is supplied. The only allowed forwarding destination is exactly `127.0.0.1:<Receiver Port>`. Loopback aliases, other ports and remote hosts are denied. The receiver token is checked after SSH authentication. Failed logins and concurrent sessions/channels are bounded; persistent failures temporarily require waiting one minute.

A plain `ssh user@phone` attempts to open a shell and is intentionally rejected. For a manual tunnel use `ssh -N -p YOUR_SSH_PORT -L 127.0.0.1:18765:127.0.0.1:YOUR_RECEIVER_PORT YOUR_USERNAME@PHONE_IP`; then a token-authenticated GhostKeys client may use that tunnel. The normal sender creates its own tunnel.

## Troubleshooting

- **Port in use:** Termux may still own 8022. Choose a different SSH port for testing; do not stop your working setup until the new one is verified.
- **Handshake timeout:** check Local Network permission for the app providing SSH. Android 17 enforces this permission for affected apps. A VPN kill switch or router isolation can also affect local traffic.
- **Authentication failed:** use the username/password set in GhostKeys, not Termux credentials. The receiver token is a separate field.
- **Channel rejected:** use the exact saved Receiver Port, not the SSH port. Forwarding elsewhere is deliberately blocked.
- **Receiver unavailable:** choose the GhostKeys keyboard and focus the editor. Starting SSH does not grant keyboard permission or arm it automatically.
- **Disconnected after hiding/changing editor:** start a fresh typing session after checking acknowledged text. Focus invalidation does not disarm the receiver.
- **Service stopped by Android:** reopen the app and Start SSH. Keep the phone awake while typing; OEM background/battery restrictions remain possible. No silent restart is attempted.

Public metadata update checks require no GitHub token. The former isolated Preview package is for testing and does not migrate into the regular app; install the regular stable APK and configure it separately. Stable receiver updates are only offered when a compatible newer stable asset exists.

For the published 2.2.0 UI, the SSH account button is labelled **Settings** inside the Built-in SSH section. In the 2.2.1 UI review build, use the header gear → **SSH account settings**. Keyboard Enable/Choose, Receiver Port and host-key fingerprint actions are also in the header Settings window.

## Pair with a sender QR scanner (2.2.2 review UI)

Tap the QR icon beside the masked token. The code is generated offline and contains only the current Wi-Fi IPv4 address, configured SSH username and receiver token, in the existing `ghostkeys-ssh` v1 format. No SSH password or port fields are encoded, so strict existing sender parsers remain compatible. Scan in Sender Settings; check the separately displayed SSH and Receiver ports and enter the password yourself. The sender still requires Save before committing the draft. Passwords and host-key trust are not imported or bypassed.

Treat the QR as a secret because it includes the receiver token. The dialog blocks screenshots and closes when backgrounded. No QR file is exported or logged. Refreshing the token invalidates a previous QR, and a new code is generated when reopened.
