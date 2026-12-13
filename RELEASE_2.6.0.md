# GhostKeys 2.6.0

Adds separate Python command-line Sender and Receiver distributions for Windows, macOS and Linux. All twelve active role branches use version 2.6.0; the ten GUI applications retain their existing functionality, protocols and approved artwork.

## CLI functionality

SSH host-key verification, password/key/agent authentication, token pairing, named profiles and optional OS-protected secrets; Character and receiver-paced Batch 2–128/default 16; 1–800 WPM, millisecond countdown, random pauses and corrected mistakes; Arm/Disarm, Pause/Resume/Stop, editor/clipboard operations, acknowledged statistics, coded diagnostics, offline help and guarded updates. The Receiver uses the operating system's SSH service and an interactive desktop. No embedded desktop SSH server, Bluetooth CLI or USB HID mode is added.

## Installation and migration

Save editor text, stop, disconnect and quit before upgrading. GUI installers retain their OS prerequisites and signing restrictions. Choose the CLI role branch and follow HOW_TO_INSTALL.md; Python 3.11+ and Git are required. CLI settings are isolated from GUI settings and do not migrate or overwrite them. Public downloads need no GitHub token. CLI wheels install their dependencies separately; they are not standalone/offline executables.

## Validation and platform limits

The release verification records distinguish tests run for 2.6.0 from reused unchanged-code evidence. Prior exact-text Mac and physical iOS results retain their original dates and scope. Native Windows and physical Linux CLI application-text acceptance remains unverified; Xvfb event tests are not hardware certification. Linux Receiver requires X11. macOS Receiver requires Accessibility permission. Windows secure/elevated input surfaces remain restricted. iOS Receiver requires a trusted HTTPS relay and selected keyboard with Full Access; development-signed IPAs expire with their provisioning profiles and are device restricted. No new physical-device/long-soak/Cloudflare performance certification is implied.

See EXECUTION_REPORT.md, CI_VERIFICATION.json, SOURCE_COMMITS.json and SHA256SUMS.txt attached to the release for final measured results and artifact status. Historical release downloads are unchanged. Website deployment is separate.

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).
