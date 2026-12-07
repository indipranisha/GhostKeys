# GhostKeys documentation

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in).

- [BRAND](BRAND.md)
- [CHANGELOG](CHANGELOG.md)
- [INSTALLATION](INSTALLATION.md)
- [README](README.md)
- [RELEASE_WORKFLOW](RELEASE_WORKFLOW.md)
- [TEST_REPORT](TEST_REPORT.md)
- [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md)
- [UI_DESIGN](UI_DESIGN.md)

- [How to install](HOW_TO_INSTALL.md)
- [How to use](HOW_TO_USE.md)
- [Cloudflare Tunnel setup (Debian sender → Mac receiver)](CLOUDFLARE_TUNNEL_GUIDE.md)
- [Known issues](KNOWN_ISSUES.md)

- [2.1.2 release plan](RELEASE_PLAN_2.1.2.md)

## Performance acceptance criteria

- **Debian Sender → macOS Receiver over Cloudflare Tunnel:** Deliver a 100-word plain-text block in **20 seconds or less (at least 300 WPM)**, with no missing or duplicate characters. See the [Cloudflare Tunnel benchmark](CLOUDFLARE_TUNNEL_GUIDE.md#performance-benchmark) for the test procedure. This is a target, not a verified result.

## Platform guides

| Platform | Sender | Receiver |
| --- | --- | --- |
| Linux | [Guides](https://github.com/indipranisha/GhostKeys/blob/sender-linux/DOCUMENTATION.md) | [Guides](https://github.com/indipranisha/GhostKeys/blob/receiver-linux/DOCUMENTATION.md) |
| macOS | [Guides](https://github.com/indipranisha/GhostKeys/blob/sender-macos/DOCUMENTATION.md) | [Guides](https://github.com/indipranisha/GhostKeys/blob/receiver-macos/DOCUMENTATION.md) |
| Windows | [Guides](https://github.com/indipranisha/GhostKeys/blob/sender-windows/DOCUMENTATION.md) | [Guides](https://github.com/indipranisha/GhostKeys/blob/receiver-windows/DOCUMENTATION.md) |
| Android candidate | [Guides](https://github.com/indipranisha/GhostKeys/blob/sender-android/DOCUMENTATION.md) | [Guides](https://github.com/indipranisha/GhostKeys/blob/receiver-android/DOCUMENTATION.md) |
| iOS candidate | [Guides](https://github.com/indipranisha/GhostKeys/blob/sender-ios/DOCUMENTATION.md) | [Prototype guides](https://github.com/indipranisha/GhostKeys/blob/receiver-ios/DOCUMENTATION.md) |

Mobile candidate branches are development builds, not stable device releases.

- [Downloads and setup](DOWNLOADS.md)
- [2.1.2 maintenance changes](MAINTENANCE_2.1.2.md)
- [Archived branch tips](BRANCH_ARCHIVE.json)

[Release 2.3.0: installation, changes and validation limits](RELEASE_2.3.0.md).

[Patch 2.3.1: fixes, installation and validation scope](RELEASE_2.3.1.md).
