<p align="center"><img src="ghostkeys-logo.svg" width="96" height="96" alt="GhostKeys logo"></p>

# GhostKeys — Android Receiver

**GhostKeys - Sent text remotely. Effortlessly!**

Version **2.4.0** · public open source · Apache 2.0 · role branch `receiver-android`

[Download / install](DOWNLOADS.md) · [Permissions](HOW_TO_INSTALL.md#permissions-and-first-run) · [How to use](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md) · [Documentation index](DOCUMENTATION.md) · [Wiki](https://github.com/indipranisha/GhostKeys/wiki)

This branch contains the **Android Receiver**. Install a Sender on the machine holding your pasted text and a Receiver on the destination. Network mode sends authenticated commands inside SSH; receivers apply text as keyboard operations in a supported focused field. Android additionally supports Bluetooth HID sending where its hardware/profile permits it. A normal laptop USB cable does not provide USB keyboard/device mode.

## What is standardized

Character/Batch typing (2–64), 1–800 WPM, millisecond timing, Humanise pauses/corrected mistakes, Start/Resume/Pause/Stop, seven editing actions, live counts, acknowledgement-based status/metrics and GhostKeys branding. [The feature matrix](FEATURE_MATRIX.md) lists intentional platform differences; native UI and OS security rules take precedence over identical pixels.

## Install and start

[Follow the Android Receiver installation guide](HOW_TO_INSTALL.md) for click and terminal/source options, dependencies and permissions. Download only the matching role package. Desktop online setup installs dependencies; Android bundles its runtime libraries; iOS installation requires Apple signing and the keyboard receiver’s HTTPS relay. Keep your token and passwords private. **No GitHub access token is needed.**

Open header Settings → SSH account settings; choose your own app-specific username/password (12–256 characters) and SSH port (normally 8022). Save, then use the Built-in SSH oval to start the foreground server. Allow notifications and Local Network if requested. Under header Settings, enable/select GhostKeys Receiver as an input method; read Android’s keyboard warning. No root, Accessibility Service or Termux is required. Arm only for the intended target field.

## Choose your two branches

| OS | Sender | Receiver |
|---|---|---|
| Linux | [sender-linux](https://github.com/indipranisha/GhostKeys/tree/sender-linux) | [receiver-linux](https://github.com/indipranisha/GhostKeys/tree/receiver-linux) |
| Windows | [sender-windows](https://github.com/indipranisha/GhostKeys/tree/sender-windows) | [receiver-windows](https://github.com/indipranisha/GhostKeys/tree/receiver-windows) |
| macOS | [sender-macos](https://github.com/indipranisha/GhostKeys/tree/sender-macos) | [receiver-macos](https://github.com/indipranisha/GhostKeys/tree/receiver-macos) |
| Android | [sender-android](https://github.com/indipranisha/GhostKeys/tree/sender-android) | [receiver-android](https://github.com/indipranisha/GhostKeys/tree/receiver-android) |
| iOS | [sender-ios](https://github.com/indipranisha/GhostKeys/tree/sender-ios) | [receiver-ios](https://github.com/indipranisha/GhostKeys/tree/receiver-ios) |


## Updates and validation

About reports public update availability and links to the repository. Desktop updates preserve source edits; Android verifies signed APK updates; iOS requires a valid Apple-signed installation. [2.4.0 changes and distribution limits](RELEASE_2.4.0.md) · [Tests and coverage](TEST_REPORT.md) · [UI standard](UI_DESIGN_STANDARD.md).

Native/hardware acceptance is limited to recorded test evidence; CI passing is not a claim of every device/desktop being physically tested.

Created with ❤️ by [Prateek Dubey](http://prateekdubey.in) · [LinkedIn](https://www.linkedin.com/in/progressiveprateek/). Preserve attribution in [NOTICE](NOTICE); licensing details are in [LICENSE](LICENSE).
