# Help and Knowledgebase

Local candidate; publication pending.

## Start here

Install the Sender on the machine containing your text, and the Receiver on the typing destination. Both must be running. Use a trusted reachable network. Keep tokens private. Desktop SSH is provided by the OS; Android Receiver includes its own SSH service. iOS Receiver uses its documented relay and keyboard extension, not an unrestricted system keyboard.

## Connect and pair

Start the receiver and its SSH service. Copy its current IP, SSH port, receiver port, SSH username and token to Sender Settings, or scan a supported pairing QR. Enter the SSH password privately. Confirm the host-key fingerprint against the destination. A connected indicator changes only after acknowledgement.

## Safe typing

Open a blank disposable field, arm the receiver, paste text in the sender, choose the countdown, then Start. Green highlighting is acknowledged text. Pause retains the cursor; Resume continues that session. Stop or Disarm interrupts playback. After a lost acknowledgement inspect the destination before restarting; do not replay blindly.

## Timing, Humanise and Batch

WPM uses five characters per word. Timing controls speed 1–800 WPM and countdown in milliseconds. Humanise controls pauses and corrected mistakes. Interval 0 disables pauses. Batch size defaults to 16 and accepts 2–128. The receiver applies pacing and Humanise without a network round trip per character. Older receivers advertising only the earlier feature remain capped at 64. Humanise values are retained when their editing controls are disabled in Batch mode.

## Named connection profiles

Open Settings → Profiles. A profile alias identifies a saved connection; it does not create an OS account. Save stores endpoints and usernames as metadata and supported secrets in protected storage. Selection fills a draft. Desktop and Sender Settings Save applies it; Android Receiver asks for explicit Apply after its services are stopped. Cancel leaves active settings unchanged. Reveal shows app-stored secrets; a receiver cannot recover system passwords or turn a password hash into plaintext. Delete removes the named copy, not a server account or separately saved active credentials.

## Text editing and counters

Cut, Copy, Paste, Select all, Undo, Redo and Clear operate on the editor. Editing is blocked while playback owns a snapshot. Counts describe the editor, while transfer statistics describe acknowledged output. A correction backspace is not counted as final source text. Compare line breaks, repeated spaces and Unicode as well as word counts.

## Permissions and platform limits

macOS Receiver needs Accessibility permission for its installed application/runtime. Linux typing depends on the supported session/backend; Wayland may require its documented input permissions. Windows secure desktops are restricted. Android requires selecting GhostKeys Keyboard and local-network access where requested. iOS Keyboard requires Full Access for its relay; secure fields and apps can reject third-party keyboards. Network mode is not a firmware USB HID device.

## Troubleshooting workflow

First check reachability and IP, then the SSH port, login, forwarding destination, token and finally the typing permission/focus. A successful SSH login does not prove the receiver HTTP port is running. A VPN, client-isolated hotspot or stale IP can block local traffic. Address already in use refers to the sender local port; stop duplicate applications before changing server settings.

## Privacy and diagnostics

Usage metrics are opt-in and best-effort. Offline collection must not delay typing or display analytics errors. Typed text, clipboard, passwords, tokens, host addresses and raw exception messages are excluded. Copy a diagnostic code rather than secrets. Never publish a QR/token or disable host-key verification to troubleshoot.

## Updates and testing

Save editor text, stop and disconnect before an update. Keep local source changes; do not discard them to force an update. Test exact text, pause/resume, Stop, Disarm, reconnect and profile persistence on each affected platform. This local candidate is unpublished; the coordinated GitHub release remains pending cross-platform validation.

## Keyboard shortcuts

Desktop uses Command on macOS and Ctrl on Windows/Linux.
,: Settings
i: About
Shift-H: Help
q: Quit
k: Connect
Shift-K: Disconnect
r: Arm
Shift-R: Disarm
x: Cut
c: Copy
v: Paste
a: Select all
z: Undo
Shift-Z: Redo
Shift-BackSpace: Clear
1: Timing
2: Humanise
3: Batch
Return: Start / Resume
p: Pause
period: Stop
Escape cancels the front dialog; in the main Sender it stops playback. Mobile uses its on-screen controls.

## GK-NET-1001 · Connection unreachable

Check the receiver address, Wi-Fi, VPN local-network rules and SSH port. Test SSH separately before changing credentials.

## GK-AUTH-1002 · SSH authentication failed

Verify the SSH username and password or key for this destination. Do not share secrets in screenshots.

## GK-NET-1003 · Forwarding refused

Start the receiver on its configured port. The SSH service must allow forwarding to that loopback port. Do not enable unrestricted forwarding.

## GK-PORT-1004 · Local port occupied

Stop the other sender or select an unused Local Port. The Receiver Port is a separate destination setting.

## GK-TOKEN-1005 · Receiver token rejected

Copy the current receiver token privately, save the sender settings, and reconnect. Refreshing a token invalidates old clients.

## GK-FOCUS-1006 · Typing destination unavailable

Select a disposable editable field. Grant the platform typing permission and check focus before resuming.

## GK-BATCH-1007 · Uncertain typing acknowledgement

Stop and compare the destination with the acknowledged highlight. Never automatically resend an uncertain batch.

## GK-UPDATE-1008 · Update blocked

Disconnect and stop typing. Preserve local edits and verify the checkout role. Never discard local changes to force an update.

## GK-STORE-1009 · Protected storage unavailable

Unlock the OS credential store or install its supported backend. GhostKeys will not save secrets as plaintext.

## GK-INPUT-1010 · Invalid settings

Use an IPv4 receiver address. Check whole-number limits: WPM 1–800, batch 2–128, ports 1–65535. Saved preferences are not replaced until Save.

## GK-PROFILE-1011 · Connection profile unavailable

Use a unique alias. Unlock protected storage, then retry. Removing a profile removes its saved secrets, not an operating-system account.

## GK-SESSION-1012 · Typing session already active

Stop or disconnect the sender before starting another send. Do not create a second session or replay text.

## GK-SESSION-1013 · Typing session ended

Stop and inspect the last acknowledged text. Reconnect, reselect the target and arm before explicitly starting a new session.

## GK-INTERNAL-1099 · Unexpected application error

Stop typing, copy the redacted diagnostic code, and report the platform and reproduction steps. Do not include tokens or text to send.
