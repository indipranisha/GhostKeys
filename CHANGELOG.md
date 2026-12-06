# 2.1.2

- Consolidate to ten canonical platform-role branches; preserve old branch tips as tags.
- Add installation download links and desktop setup launchers.
- Fix desktop update discovery from historical local branch names while preserving role validation.
- Align source version metadata; mobile packages remain test candidates.

# 2.1.1

- Add linked creator attribution and installation, usage, known-issue and documentation index guides.
- Keep mobile candidates separate from validated stable desktop packages.

# Changelog

## 2.1.0 — Android receiver development candidate

- Added an Android 12+ user-enabled keyboard receiver with a loopback-only HTTP listener for an external SSH forward.
- Added private token generation and rotation, manual persistent arming, one-sender connection lease, focused-field typing, Space and Return key events, corrected-key acknowledgement and transfer counters.
- Added receiver controls for keyboard selection, token copy and visibility, and configurable local port.
- Debug compilation and Android lint pass. End-to-end device and signed release gates remain open.
