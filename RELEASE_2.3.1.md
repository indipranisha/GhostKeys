# GhostKeys 2.3.1 — receiver-windows

A coordinated patch release keeps all ten role versions at 2.3.1 (mobile build 2003001).

## Fixes

- Desktop receivers refresh IPv4 discovery when generating a QR, handle missing/IPv6-only addresses with an actionable message, and offer an optional QR pairing IPv4 override. QR v1 remains IPv4-only and contains no SSH password.
- Android Sender records explicit credential entry/selection for the exact SSH host, port and username. Re-entering an identical password is accepted; inherited credentials cannot silently follow another destination.
- Desktop updates run from a detached official branch snapshot, preserving tracked edits, untracked files, local branches and local commits.
- iOS Sender provides native Done controls for the editor and numeric preferences. Both iOS roles now have physical connection/typing evidence; consult their test reports for coverage and remaining limitations.

Android Receiver runtime logic is unchanged; its version and documentation are synchronized. No new transport or authentication protocol is introduced. Personal Team iOS packages are restricted to registered devices and expire; they are not App Store/TestFlight distributions. Public repository downloads need no GitHub token. Desktop installers download runtime dependencies.

[Installation](HOW_TO_INSTALL.md) · [Known issues](KNOWN_ISSUES.md) · [Release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.3.1)
