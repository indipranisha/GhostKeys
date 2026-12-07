# GhostKeys 2.3.1 — receiver-macos

[Download installer/test package](https://github.com/indipranisha/GhostKeys/releases/tag/v2.3.1)

Extract the matching setup ZIP, then double-click **Install GhostKeys Receiver.command**. If macOS blocks it, use Finder → Open and review the warning. The online setup is unsigned; Python 3.11+ with Tk and Git are required. Homebrew can supply Python/Tk.

Public downloads require no GitHub token. Desktop setup downloads dependencies from the Internet; it is not an offline or vendor-signed binary. Configuration and credential storage remain on your device.

## Terminal/source installation

```sh
git clone --branch receiver-macos --single-branch https://github.com/indipranisha/GhostKeys.git
```

Follow [installation instructions](HOW_TO_INSTALL.md), [usage](HOW_TO_USE.md) and [known issues](KNOWN_ISSUES.md). Only the ten sender/receiver platform branches are maintained. Earlier branch heads are preserved as archive tags.

## Native online setup package

Alternatively download the unsigned `online-setup.pkg` for this role from the same release. Installing it adds **GhostKeys Sender Setup** or **GhostKeys Receiver Setup** to Applications. Open that setup app to download dependencies and install the normal GhostKeys application in your user account. The package requires administrator approval; it does not bypass Gatekeeper or grant Accessibility/SSH permissions. It is an online bootstrap, not a self-contained app. Build it locally with `python3 build_online_setup.py output.pkg`.
