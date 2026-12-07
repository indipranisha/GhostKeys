# GhostKeys 2.3.0 — receiver-ios

[Download installer/test package](https://github.com/indipranisha/GhostKeys/releases/tag/v2.3.0-ios-receiver.1)

Download the matching **iOS simulator test ZIP**, extract it on a Mac with Xcode, boot an iPhone Simulator and double-click **Install Simulator Test.command**. This is not an iPhone IPA. Physical-device installation requires your own Apple signing team and Xcode. See TEST_BUILD_INSTALL.md.

Public downloads require no GitHub token. Desktop setup downloads dependencies from the Internet; it is not an offline or vendor-signed binary. Configuration and credential storage remain on your device.

## Terminal/source installation

```sh
git clone --branch receiver-ios --single-branch https://github.com/indipranisha/GhostKeys.git
```

Follow [installation instructions](HOW_TO_INSTALL.md), [usage](HOW_TO_USE.md) and [known issues](KNOWN_ISSUES.md). Only the ten sender/receiver platform branches are maintained. Earlier branch heads are preserved as archive tags.

## Signed test iPhone package

[Download the development-signed IPA](https://github.com/indipranisha/GhostKeys/releases/download/v2.3.0-ios-receiver.1/GhostKeys-2.3.0-ios-receiver-development-signed.ipa) · [Installation and provisioning limits](SIGNED_INSTALL.md). Restricted to the registered test iPhone; provisioning expires 13 December 2026. This is not general public iPhone distribution.
