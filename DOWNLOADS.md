# GhostKeys 2.1.2 — receiver-macos

[Download installer/test package](https://github.com/indipranisha/GhostKeys/releases/tag/v2.1.2)

Extract the matching setup ZIP, then double-click **Install GhostKeys Receiver.command**. If macOS blocks it, use Finder → Open and review the warning. The online setup is unsigned; Python 3.11+ with Tk and Git are required. Homebrew can supply Python/Tk.

Public downloads require no GitHub token. Desktop setup downloads dependencies from the Internet; it is not an offline or vendor-signed binary. Configuration and credential storage remain on your device.

## Terminal/source installation

```sh
git clone --branch receiver-macos --single-branch https://github.com/indipranisha/GhostKeys.git
```

Follow [installation instructions](HOW_TO_INSTALL.md), [usage](HOW_TO_USE.md) and [known issues](KNOWN_ISSUES.md). Only the ten sender/receiver platform branches are maintained. Earlier branch heads are preserved as archive tags.
