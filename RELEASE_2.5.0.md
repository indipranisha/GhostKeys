# GhostKeys 2.5.0

Coordinated Sender and Receiver update for Windows, macOS, Linux, Android and iOS. Existing authentication, host-key/TLS verification, focus checks and no-replay safeguards remain required.

## New and improved

- Batch sizes 2–128, default 16; legacy receivers negotiate their supported limit. Receiver-paced Humanise keeps character order while avoiding a network round trip for every paced character.
- Labeled preference switches, named connection profiles with explicit Save/Cancel, Help, shortcuts and coded diagnostics. Optional usage metrics remain off by default and fail silently offline; credentials and typed text are excluded.
- Desktop UI, tray/restore, settings, status-copy and update fixes from the tested candidate.
- iOS Help/Privacy presentation and unsaved QR-draft preservation; accurate host-key validation. Settings has one toolbar QR control. Real iPhone Sender-to-Mac exact-text Character and Batch checks passed on the preceding same-logic candidate (116 and 153 characters).
- Approved blue SENDER and red RECEIVER app icons, retaining the original unoutlined project logo for shared branding.

## Installation and migration

Choose the role-specific installation guide from BUILD_GUIDE.md. Public downloads require no GitHub token. Preserve your editor text and settings, stop typing, disconnect and quit before upgrading. Sender and Receiver use matching 2.5.0 version metadata; upgrade both ends for the 128-character capability.

Desktop ZIPs are source/online installers. macOS PKGs are unsigned online setup packages, not notarized offline app bundles. Android release APKs must retain the existing production certificate; preview/debug packages are separate. iOS development IPAs are registered-device test distributions, expire with their profiles and require trust/developer setup; they are not universal or permanent App Store installs.

Network QR v1 contains IPv4, SSH username and Receiver token only. Passwords, ports and verified SSH host public keys remain manual/private settings. A missing host key is not evidence of an incorrect receiver token. Linux Receiver requires X11. Android Receiver requires the selected GhostKeys input method and its built-in SSH service; no Termux is required. iOS Receiver requires its trusted HTTPS relay and Full Access keyboard. Bluetooth HID sending is Android-only and hardware-dependent. No USB HID mode is shipped.

## Verification and limits

Release assets include exact source revisions, local/package verification, native CI results and SHA-256 checksums. Read those records for executed tests and skips. Older physical tests remain dated evidence, not new checks on every OS. Fresh exhaustive physical-device, accessibility, resource/soak and WAN/Cloudflare performance certification is not claimed. Existing iOS Sender Swift 5 Sendable warnings are documented; host-key verification remains enforced.

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).
