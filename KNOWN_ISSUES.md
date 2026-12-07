# iOS sender known issues

- Physical iPhone installation and complete physical receiver interoperability remain unverified. Device distribution needs Apple signing/provisioning.
- The simulator app has test-only Keychain entitlements; device builds use the normal signing team. Failed secret saves now show an error.
- Current authentication is password-based; private-key and keyboard-interactive authentication are not implemented in this candidate. Do not weaken a server policy to accommodate the test app.
- The trusted host public key must be a supported Ed25519/ECDSA key verified through a trusted source. Changed keys are rejected.
- This build provides Network sending, not Bluetooth HID sending.
- Test packages are installed manually; the About update link opens GitHub rather than silently replacing an iOS app.
- High-WPM throughput, long-duration battery, extensive font/device matrices and physical lifecycle behaviour are not certified.

[Installation](TEST_BUILD_INSTALL.md) · [Test evidence](TEST_REPORT.md).

Current release-gate status and physical testing evidence: [iOS publication report](IOS_PUBLICATION_2.3.0.md). Camera QR decoding and final Sender exact-destination acceptance are pending.
