# Android receiver phone setup

The regular **2.2.0 stable receiver includes its own SSH server**. Termux and an external SSH account are no longer prerequisites.

Follow [How to install](HOW_TO_INSTALL.md) for the signed APK, permissions, keyboard selection and migration from the isolated preview or an external server. Follow [How to use](HOW_TO_USE.md) and [Built-in SSH setup](EMBEDDED_SSH.md) to configure the login and sender.

Regular receiver defaults: **SSH Port 8022** (configurable), **Receiver Port 8765** (configurable). Choose another SSH port such as 8023 if 8022 is occupied. The previous separate Preview app defaults to Receiver Port 8766; do not reuse that value blindly for the regular app. Passwords and receiver tokens are separate.

See [known issues](KNOWN_ISSUES.md) for network/permission failures and [test evidence](TEST_REPORT.md) for measured validation and remaining limitations.
