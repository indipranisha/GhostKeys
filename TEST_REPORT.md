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

## Sender transport and credential fixes

Review during SSH testing found channel creation outside the network event loop, which the NIOSSH API documents as unsafe. Channel creation is now scheduled on that loop, bounded by an eight-second timeout, and late channels are closed. The exact production SSHTransport source was compiled into a native test executable: password authentication, pinned ECDSA host key, direct-tcpip forwarding and a six-character `A  B\nC` text protocol exchange passed; a different host key was rejected. This used a recording HTTP backend, not a physical receiver or OS input. The initial fixture's HTTP/1.0 response was corrected to match the receiver protocol's HTTP/1.1 before the passing run.

Keychain writes no longer delete existing values before replacing them or silently ignore an OSStatus failure. A failed secret save returns an error before persisting preferences and attempts to restore prior secret values. Simulator builds use a test-only Keychain entitlement selected for the simulator SDK; physical-device provisioning is unchanged. An XCTest on iPhone 17 Pro / iOS 26.5 saved fixture credentials, created a new SenderModel, verified reload and restored the previous profile. It passed with the current source. The entitlement is not a device signing identity.

Release simulator and unsigned generic iOS device compilation passed after the transport/credential changes. The simulator installer must ship the built simulator app, including its Xcode-injected simulator entitlements. Physical hardware installation still requires Apple signing.

Settings failure isolation: the Settings form now applies a draft through a snapshot/rollback operation. A rejected save restores the active profile/password/token as well as retaining the saved profile, so cancelling after a failed save cannot activate an unsaved draft. A second XCTest covers invalid-port rejection and active/persisted profile preservation. CI uses one Debug simulator test build to avoid recompiling all SSH dependencies in both Release and Debug; the distributed universal Release simulator package is built and verified locally. CI artifact architecture follows the test runner's simulator.

Zero countdown persistence was also corrected: a stored zero is now distinguished from an absent setting rather than being reset to the 1000 ms default. The credential reload test includes that valid zero value and restores the previous countdown afterwards.

Final local XCTest evidence: both credential/countdown persistence and rejected-draft isolation passed (2 tests, 0 failures, 0 skips). The final universal Release simulator app and unsigned device-target app compiled successfully.
