# Install GhostKeys Receiver on iOS

**Historical hardware evidence: iOS Sender and Receiver 2.5.1 passed the documented exact-text workflows on 11 December 2026. The 2.6.0 release preserves that logic; no fresh physical-device pass is implied.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.


**Complete guide:** [installation, permissions, connection, usage and troubleshooting](INSTRUCTIONS.md) · [all ten builds](BUILD_GUIDE.md).

Version **2.6.0** · branch `receiver-ios` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0)

## Installation choices

Requires iOS 16+ and an Apple-signed build. The [release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0) provides `GhostKeys-2.6.0-receiver-ios-development-signed.ipa` for the registered test iPhone, source, and an Apple Silicon simulator ZIP. A simulator app cannot be installed on an iPhone. The development IPA is not general-public App Store/TestFlight distribution.

The published Personal Team profile expires according to the embedded signing profile; see [signed package details](SIGNED_INSTALL.md). Free Personal Team profiles normally last seven days. Paid development profiles also expire; App Store distribution avoids this development-profile refresh but requires Apple review. GitHub hosting does not extend Apple signing validity.

## Install the registered-device IPA

Download and verify SHA256SUMS.txt, extract the IPA on a Mac with Xcode, connect/unlock the registered iPhone with Developer Mode enabled, then install:

```sh
xcrun devicectl list devices
xcrun devicectl device install app --device YOUR_DEVICE_ID "Payload/GhostKeys Receiver.app"
```

Trust your own development identity in Settings → General → VPN & Device Management if iOS requests it. Install over the same app to preserve data. A different iPhone needs its own valid signing/provisioning; an expired profile requires re-signing/installing.

## Build with your Apple Account

Clone `receiver-ios`. Open the included Xcode project, select the GhostKeysReceiver target → Signing & Capabilities → Automatic Signing → your team. Build/Run on your device. XcodeGen can regenerate the project from project.yml; preserve your local signing-team selection. No private signing key is stored in this public repository.

For the simulator, use [simulator installation](TEST_BUILD_INSTALL.md). iOS does not allow the app to silently replace itself from GitHub or force-quit; About opens the current release and the app switcher closes it.

## Permissions and first run

Add GhostKeys Keyboard under Settings → General → Keyboard → Keyboards and enable Allow Full Access for its network transport. Configure a trusted HTTPS relay on your Mac/Linux SSH host, allow Local Network after the foreground relay check, copy the keyboard relay settings, select the keyboard in a target field, then use Paste relay and its Network oval. Its Receiver oval controls local arming. The iPhone does not run SSH and cannot receive into secure fields or apps blocking custom keyboards.


## Relay transport

Follow [complete transport setup](TRANSPORT_SETUP.md) to provision HTTPS trust and two separate tokens. The sender token authenticates SSH-forwarded receiver commands; the keyboard token authenticates the selected iOS keyboard. Never interchange them or disable TLS validation. Copy settings into the keyboard explicitly; importing a QR for a Network sender is a different flow.

## Upgrade and recovery

About checks/opens the GitHub release; iOS still requires a valid Apple-signed installation. Update the existing bundle in place through supported Xcode/device installation. Renew before the actual embedded profile expiry. Do not delete the app to renew signing; deleting it may reset preferences while some Keychain items survive. Use the app switcher to close the app; an iOS app cannot silently replace itself from GitHub or force-quit its process. Receiver users should switch keyboards/end remote input before removing it.

## Controls, profiles and offline help

[Candidate controls and connection profiles](CONTROLS_AND_PROFILES.md) · [Help knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Keyboard shortcuts](SHORTCUTS.md) · [Metrics and privacy](googleanaytics.md).

These controls are included in 2.6.0. Use this role’s download and installation instructions; review platform-specific permissions and verification limits before typing.

## Version 2.6.0 changes

Version 2.6.0 includes the fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). [Historical candidate evidence](CROSS_PLATFORM_VALIDATION.md) retains its original dates and scope; consult the 2.6.0 release records for final CI, signing and package verification. Physical-platform limits are explicit in the release notes.

### Installing version 2.6.0

Download the role-specific setup from [Downloads](DOWNLOADS.md), verify SHA256SUMS.txt, then use the click installer or documented terminal installation above. Desktop packages install their online dependencies; macOS setup PKGs are unsigned online bootstrap packages. Preserve the extracted source folder when required for future updates. `prepare_candidate.py` remains an optional developer snapshot tool, not the stable installer.
