# iOS sender 2.1.0 candidate validation

Date: 2026-12-05. This report covers the isolated `work/sender-ios-2.1.0` development branch, not a stable release.

## Passed

- Xcode 26.6 with iOS 26.5 SDK: simulator build using `CODE_SIGNING_ALLOWED=NO` succeeded for arm64 and x86_64. The [exact-commit GitHub macOS runner](https://github.com/indipranisha/GhostKeys/actions/runs/47539961544) also passed an unsigned Release simulator build.
- The app installed and launched on an iPhone 17 Pro iOS 26.5 simulator. Visual screenshot review found and resolved launch-screen letterboxing. The final screenshot shows the main controls, editable text area, and typing settings without clipping at the default font size.
- Build-time inspection confirmed the SSH host key is checked against an explicitly provided OpenSSH public key. Password and receiver token are stored with device-only Keychain accessibility.
- Source-level protocol inspection confirms each send uses the receiver's `begin`, `key`/`corrected_key`, and `stop` operations, with receiver feature checks. Spaces and line breaks travel as individual key operations. This is not a live interoperability result.
- Source review found and fixed two lifecycle risks: long pauses could outlast the receiver lease, and a timed-out SSH child channel could complete the same response promise twice. The revised code builds; live timeout and long-pause tests remain open.

## Open gates

- No valid Apple code-signing identity is installed. Physical device installation and IPA distribution were not run.
- Live SSH authentication/forwarding to a receiver, focus changes, reconnection, repeated sends, background transitions, and full preference persistence have not been tested on a phone.
- Android 12 receiver and desktop receiver interoperability with this iOS sender remain unverified.
- Accessibility, larger font sizes, VoiceOver, dark appearance, extended stability, latency, battery, and resource measurements remain unverified.
- Swift 5 mode compiles the app; Swift 6 strict concurrency verification remains open.
- No stable release should be published until the applicable gates in `RELEASE_WORKFLOW.md` pass.

## Test package preparation

Release simulator and unsigned Release generic iOS device builds were executed successfully again with Xcode 26.6. The test distribution includes a simulator app and a command launcher; a physical iPhone IPA cannot be produced without Apple signing/provisioning. Existing simulator/source checks remain applicable to the unchanged sender logic. Live physical SSH interoperability remains open.
