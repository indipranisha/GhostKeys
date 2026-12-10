# Diagnostic codes

Codes identify the failing stage without disclosing credentials or text. Unexpected failures use GK-INTERNAL-1099.

## GK-NET-1001 — Connection unreachable

Check the receiver address, Wi-Fi, VPN local-network rules and SSH port. Test SSH separately before changing credentials.

## GK-AUTH-1002 — SSH authentication failed

Verify the SSH username and password or key for this destination. Do not share secrets in screenshots.

## GK-NET-1003 — Forwarding refused

Start the receiver on its configured port. The SSH service must allow forwarding to that loopback port. Do not enable unrestricted forwarding.

## GK-PORT-1004 — Local port occupied

Stop the other sender or select an unused Local Port. The Receiver Port is a separate destination setting.

## GK-TOKEN-1005 — Receiver token rejected

Copy the current receiver token privately, save the sender settings, and reconnect. Refreshing a token invalidates old clients.

## GK-FOCUS-1006 — Typing destination unavailable

Select a disposable editable field. Grant the platform typing permission and check focus before resuming.

## GK-BATCH-1007 — Uncertain typing acknowledgement

Stop and compare the destination with the acknowledged highlight. Never automatically resend an uncertain batch.

## GK-UPDATE-1008 — Update blocked

Disconnect and stop typing. Preserve local edits and verify the checkout role. Never discard local changes to force an update.

## GK-STORE-1009 — Protected storage unavailable

Unlock the OS credential store or install its supported backend. GhostKeys will not save secrets as plaintext.

## GK-INPUT-1010 — Invalid settings

Use an IPv4 receiver address. Check whole-number limits: WPM 1–800, batch 2–128, ports 1–65535. Saved preferences are not replaced until Save.

## GK-PROFILE-1011 — Connection profile unavailable

Use a unique alias. Unlock protected storage, then retry. Removing a profile removes its saved secrets, not an operating-system account.

## GK-SESSION-1012 — Typing session already active

Stop or disconnect the sender before starting another send. Do not create a second session or replay text.

## GK-SESSION-1013 — Typing session ended

Stop and inspect the last acknowledged text. Reconnect, reselect the target and arm before explicitly starting a new session.

## GK-INTERNAL-1099 — Unexpected application error

Stop typing, copy the redacted diagnostic code, and report the platform and reproduction steps. Do not include tokens or text to send.

## GK-HOSTKEY-1014 — iOS SSH trust

The Sender requires the verified full SSH host public-key line before connecting. QR v1 deliberately carries only IP, username and token; it does not carry SSH trust, password or ports. On the intended macOS/Linux SSH host, read `/etc/ssh/ssh_host_ed25519_key.pub` and verify it directly. Paste the full `ssh-ed25519 …` line into Sender Settings → Trusted SSH host public key. A SHA256 fingerprint alone is not that public key. Never paste a private key or disable verification. A changed host key must be verified before replacement. Missing trust is separate from a rejected Receiver token.
