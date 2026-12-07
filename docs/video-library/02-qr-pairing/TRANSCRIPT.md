# QR pairing without sharing passwords

Import pairing details, review the draft, and save deliberately.

## 1. Choose a reachable IPv4

- QR v1 needs the receiver’s LAN IPv4.
- Do not use an IPv6 address or a dash.
- Use the IPv4 override when needed.

Choose an address the Sender can reach.

## 2. Scan on a supported Sender

- Show the Receiver’s private QR.
- Open the Sender’s QR scanner.
- Manual settings entry remains available.

Android and iOS Senders support camera import.

## 3. Check password and ports

- QR v1 imports IP, username and token.
- Enter the SSH password separately.
- Inspect SSH and Receiver ports.

QR v1 does not contain passwords or ports.

## 4. Save applies the imported draft

- Save commits the new settings.
- Cancel keeps the active settings.
- Refresh invalidates the old receiver token.

Token refresh does not change the SSH password.

**Scan. Review. Save privately.** The receiver token and its QR are secrets.
