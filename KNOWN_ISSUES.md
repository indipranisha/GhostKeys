# Android receiver known issues

- The APK contains no SSH server. A separate phone service must provide authentication and loopback forwarding.
- Physical phone SSH interoperability has not been tested here. Emulator protocol checks are not physical-device acceptance.
- Android can stop the keyboard process or the external SSH process; selection, focus, background restrictions and port availability matter.
- Secure fields or apps that reject third-party input methods are unsupported.
- Test APK signatures can differ between CI builds; an incompatible earlier receiver test APK may need removal, losing its settings/token. The sender is a separate app.

[Installation and resolutions](PHONE_TEST_INSTALL.md) · [Test evidence](TEST_REPORT.md).
