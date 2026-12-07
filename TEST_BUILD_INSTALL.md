# iOS sender test build

The simulator ZIP contains **GhostKeys Sender.app** and **Install Simulator Test.command**. On a Mac with Xcode installed, extract the ZIP, open Xcode's iOS Simulator and start an iPhone. Double-click the command file to install and launch. Or run `xcrun simctl install booted "GhostKeys Sender.app"`, followed by `xcrun simctl launch booted dev.ghostkeys.sender.ios`. The simulator must support the app's SDK/deployment target.

This is an iOS Simulator package, not an iPhone IPA. Local Personal Team signing was used for physical tests; public phone distribution is not configured. To install on an actual phone, open the included source Xcode project, choose your own signing team for all targets, select the connected phone and Run. Xcode handles provisioning; do not disable device security or use an unsigned IPA.

Configure the Network profile with a verified SSH host key and receiver token. Check the existing README for sender controls and security requirements. Physical SSH/receiver interoperability is not certified by the simulator build.

The simulator sender carries an ad-hoc signature and simulator-only Keychain entitlement, allowing fixture credentials to be saved without an Apple account. Do not apply `SimulatorTest.entitlements` to a physical-device build; Xcode uses it only for the simulator SDK. Device signing still needs your normal Apple team. If the Keychain cannot save, Settings now reports the error and does not claim success.
