# Android receiver known issues

- The APK contains no SSH server. A separate phone service must provide authentication and loopback forwarding.
- Physical phone SSH interoperability has not been tested here. Emulator protocol checks are not physical-device acceptance.
- Android can stop the keyboard process or the external SSH process; selection, focus, background restrictions and port availability matter.
- Secure fields or apps that reject third-party input methods are unsupported.
- Official receiver packages retain the owner signing identity. Earlier debug-signed test APKs may require removal before installing the signed package, losing their settings/token. The sender is a separate app.

[Installation and resolutions](PHONE_TEST_INSTALL.md) · [Test evidence](TEST_REPORT.md).
