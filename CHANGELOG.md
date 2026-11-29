# Changelog

Versions use Semantic Versioning. Before 1.0, a minor release may change the network protocol; upgrade both endpoints together.

## 0.12.0

- Redesign sender/receiver layouts with consistent spacing, grouped controls and state feedback.
- Add editor clipboard toolbar, field context menus and explicit cross-platform clipboard shortcuts.
- Preserve receiver arming until explicit Disarm; focus/escape/disconnect/session end no longer disarm.
- Add About dialog with repository and developer credit.

## 0.11.1

- Receiver: add Copy Token button with clipboard confirmation and failure feedback.
- Sender: version alignment; protocol unchanged.

## 0.11.0

- Add Update button to sender and receiver, locked to the installed role branch.
- Record installation source, fetch/fast-forward Git updates, refresh Python dependencies and desktop launchers.
- Protect settings/tokens and refuse updates during active use or with modified/divergent sources.
- Add offline updater integration tests.

## 0.10.0

- Sender: verified SSH tunnel from Settings, OS credential storage, live authenticated connection status and text throughput.
- Sender: millisecond countdown and pause settings, 400 WPM maximum, fixed/random pauses, exact-position pause/resume with remaining delay retained.
- Receiver: persistent token, single-sender connection ownership and heartbeat disconnect detection, peer metadata and throughput display.
- Receiver: tray/menu-bar controls, desktop launcher, Mac Applications bundle; arming remains local and has no expiry timer.
- Windows receiver: correct native INPUT union size for SendInput.
- Role-specific protocol/playback tests and installation documentation.

## 0.9.0

- Initial millisecond timing, 400 WPM, playback pause/resume and connection metadata.

## 0.8.0

- Initial separate Windows/Linux senders and macOS/Windows/Linux receivers over an SSH-forwarded loopback protocol.
