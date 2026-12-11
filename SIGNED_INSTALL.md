# GhostKeys iOS Receiver — signed test installation

Version 2.5.1, Apple Development / Personal Team signing. Apple reissued the profiles on 10 December 2026. Effective provisioning expiry is 17 December 2026 at 16:37:32 IST; this includes the keyboard extension where applicable. The free Personal Team maximum is seven days from issuance, with no unlimited-expiry development option. This package is restricted to the registered test iPhone; it is not an App Store, TestFlight, enterprise or general public installation package. The embedded Apple provisioning profile contains signing and registered-device metadata, as required by this installation method. No signing private key is included.

Download the matching development-signed IPA and verify it with `shasum -a 256`. On a Mac with Xcode, connect your registered iPhone with Developer Mode enabled, unlock it, and extract the IPA using Archive Utility or `unzip`. Then install the extracted application:

```sh
xcrun devicectl list devices
xcrun devicectl device install app --device YOUR_DEVICE_ID "Payload/GhostKeys Receiver.app"
```

If prompted, trust your own developer identity under Settings → General → VPN & Device Management. A different phone requires rebuilding with your signing team and provisioning. Expired profiles require a fresh signed build. Deleting the app resets local app data; Keychain entries can survive uninstall.

For Receiver: enable GhostKeys Keyboard in Settings → General → Keyboard → Keyboards, enable Full Access for remote network typing, and configure your trusted HTTPS relay. The earlier temporary test certificate has been removed.
