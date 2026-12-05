# GhostKeys — iOS Receiver candidate

This branch contains an iOS companion app and custom keyboard extension. Version 2.1.0 is **a development candidate, not a published receiver**. It provides local keyboard input and a text-field preview. Remote text delivery is not implemented or enabled.

## Build and inspect

Use Xcode 26 with an iOS 16+ simulator or a configured Apple development signing team:

```sh
xcodebuild -project GhostKeysReceiver.xcodeproj -scheme GhostKeysReceiver \
  -configuration Debug -destination 'generic/platform=iOS Simulator' \
  CODE_SIGNING_ALLOWED=NO build
```

The companion app includes a text field for checking the keyboard. On a device or simulator, add **GhostKeys Keyboard** in Settings → General → Keyboard → Keyboards, then select it with the globe key in a normal text field. The keyboard has letters, numbers, Space, Return, Delete, Shift and a keyboard-switch key. It is intended to keep basic typing available without any network connection.

## Permission and security state

The extension currently sets `RequestsOpenAccess` to false. It has no network listener, token, SSH server, cloud relay or shared text store. No remote sender can connect to it yet. Do not enable Full Access for this candidate; it is unnecessary. Text entered through the keyboard goes only to the active iOS text field through Apple's `textDocumentProxy`.

Apple does not permit a custom keyboard in every context, including secure password fields and some apps' own input controls. Even after a transport is added, this cannot be an always-on system HID keyboard. A future network design needs a clear trust model, a way to reach the active extension, and an on-device test before any release claim.

## Current limitations

- No remote SSH/relay transport, pairing, arm/disarm or update delivery.
- No production signing identity or physical iPhone test in this workspace.
- Keyboard activation and text insertion need interactive simulator/device verification.
- No finished app icon or App Store packaging.

The source is [Apache 2.0 licensed](LICENSE). See [test evidence](TEST_REPORT.md) and the [GhostKeys repository](https://github.com/indipranisha/GhostKeys).

## Documentation

[All guides](DOCUMENTATION.md) · [Install](HOW_TO_INSTALL.md) · [Use](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md)

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).
