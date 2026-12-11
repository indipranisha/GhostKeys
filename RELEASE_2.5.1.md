# GhostKeys 2.5.1

Coordinated maintenance release for all ten Sender/Receiver branches on Windows, macOS, Linux, Android and iOS.

## Changes

- Approved app artwork now uses the supplied 4 px blue Sender or red Receiver ghost outline. Dark eyes, thin colored eye rings, centered role labels and white space bars remain as approved. Native icon formats and embedded role assets are refreshed.
- Shared project branding uses the approved 4 px grey outline, original dark eyes without rings and blank white space bar. README banners, website source favicon/social artwork and current illustrated demo branding are refreshed; historical release assets are unchanged.
- Corrected current installation/build guides that incorrectly described shipped 2.5.0 controls as unpublished. Version metadata and current download links are synchronized to 2.5.1.
- No intended changes to authentication, host trust, text delivery, pacing, profiles or security controls. Batch remains 2–128 characters, default 16; old peers negotiate their supported cap.

## Stabilization during validation

Android device tests exposed a host-trust dialog lifecycle exception when SSH callbacks updated dialog state from a worker thread. Those dialog updates now run on Android’s main thread; explicit fingerprint approval remains required. Native macOS profile-selection tests now map their parent window before sending UI events, and the iOS exact-text protocol test uses a bounded monotonic wait suitable for shared CI scheduling. Exact-output/security assertions remain enforced.

## Install and upgrade

Select your role and OS from [BUILD_GUIDE.md](https://github.com/indipranisha/GhostKeys/blob/sender-linux/BUILD_GUIDE.md). Public downloads need no GitHub token. Save editor text, stop playback, disconnect and quit before installing. Preserve private settings and keys. Use SHA256SUMS.txt to verify downloads.

Desktop ZIPs and click installers are source/online setups with online dependencies. macOS setup PKGs are unsigned bootstrap packages, not notarized offline app bundles. Linux Receiver requires X11. Windows Receiver runs in the interactive desktop. Android official APKs retain the production signing certificate for in-place upgrades. Android Receiver uses its built-in SSH service and selected GhostKeys Keyboard; Termux is not needed.

iOS development-signed IPAs are restricted to registered devices, require Developer Mode/trust, and expire with their embedded provisioning profiles. They are not App Store distributions or permanent installs. iOS Receiver uses a trusted HTTPS relay and a keyboard with Full Access. Read the included signed-install guides and profile-expiry report.

## Post-release iOS hardware validation — 11 December 2026

**Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps. Fresh installed-device results cover Sender Character/Batch exact Mac destination text and Receiver Character/Batch exact iPhone field text, pause/resume and disarmed rejection. The report separates the actual Sender GUI path from the Mac Sender engine fixture and records completed trust/settings cleanup. No version bump or historical release-asset change accompanies this documentation update.

## Validation and limits

See EXECUTION_REPORT.md, CI_VERIFICATION.json, SOURCE_COMMITS.json and the package/security/signing verification records attached to this release. Native CI and local build results are distinguished from physical-device tests. Previously executed same-logic typing tests are historical evidence, not fresh tests of every OS/device combination. Fresh exhaustive physical-device, accessibility, resource/soak and Cloudflare performance certification is not claimed.

Website source is updated in the repository; live hosting deployment is separate. Existing screenshots/illustrative app artwork and historical release downloads are preserved.

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).
