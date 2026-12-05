# iOS receiver 2.1.0 candidate validation

The unsigned Debug and Release simulator builds passed with Xcode 26.6. The extension is embedded with bundle identifier `dev.ghostkeys.receiver.ios.keyboard`; its `RequestsOpenAccess` flag is false. The companion app installed and launched in the iPhone 17 Pro iOS 26.5 simulator. A screenshot showed the logo, onboarding text and preview field without clipping at default font size.

The Mac locked before interactive keyboard activation, so Space, Return, Delete, keyboard switching and text-field insertion are **not yet verified**. There is no network receiver implementation, physical iPhone test, signed build, accessibility audit, performance baseline or remote interoperability result. This branch must not be published as a stable receiver.
