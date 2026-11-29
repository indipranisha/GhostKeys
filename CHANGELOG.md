# Changelog

## 0.8 — 2026-11-29

First versioned release of SSH HID Keyboard.

- Windows and Linux sender with a Mac receiver over an encrypted SSH tunnel.
- Configurable typing speed and random pauses; Space and Return keyboard events.
- Local arming, stop controls, session token, and focus-change protection.
- Windows and Linux setup checks and separate installation branches.

The application sends synthetic keyboard events through the Mac receiver. It does not make a laptop appear as a physical USB HID keyboard.
