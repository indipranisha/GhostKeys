# iOS receiver test build

The simulator ZIP contains **GhostKeys Receiver.app** and **Install Simulator Test.command**. On a Mac with Xcode installed, extract the ZIP, open Xcode's iOS Simulator and start an iPhone. Double-click the command file to install and launch. Or run `xcrun simctl install booted "GhostKeys Receiver.app"`, followed by `xcrun simctl launch booted dev.ghostkeys.receiver.ios`. The simulator must support the app's SDK/deployment target.

This is an iOS Simulator package, not an iPhone IPA. Local Personal Team signing was used for physical tests; public phone distribution is not configured. To install on an actual phone, open the included source Xcode project, choose your own signing team for all targets, select the connected phone and Run. Xcode handles provisioning; do not disable device security or use an unsigned IPA.

[Receiver transport setup and Full Access permission](TRANSPORT_SETUP.md).
