# iOS sender test build

The simulator ZIP contains **GhostKeys Sender.app** and **Install Simulator Test.command**. On a Mac with Xcode installed, extract the ZIP, open Xcode's iOS Simulator and start an iPhone. Double-click the command file to install and launch. Or run `xcrun simctl install booted "GhostKeys Sender.app"`, followed by `xcrun simctl launch booted dev.ghostkeys.sender.ios`. The simulator must support the app's SDK/deployment target.

This is an iOS Simulator package, not an iPhone IPA. No Apple signing identity is available in the current environment. To install on an actual phone, open the included source Xcode project, choose your own signing team for all targets, select the connected phone and Run. Xcode handles provisioning; do not disable device security or use an unsigned IPA.

Configure the Network profile with a verified SSH host key and receiver token. Check the existing README for sender controls and security requirements. Physical SSH/receiver interoperability is not certified by the simulator build.
