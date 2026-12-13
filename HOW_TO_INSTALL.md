# Install GhostKeys Receiver on macOS

**Historical hardware evidence: iOS Sender and Receiver 2.5.1 passed the documented exact-text workflows on 11 December 2026. The 2.6.0 release preserves that logic; no fresh physical-device pass is implied.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

**Complete guide:** [installation, permissions, connection, usage and troubleshooting](INSTRUCTIONS.md) · [all ten builds](BUILD_GUIDE.md).

Version **2.6.0** · branch `receiver-macos` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0)

## Requirements

macOS with Git and Python 3.11+ including Tk/venv. The installer can use an existing Homebrew Python/Tk; install Homebrew or a Python/Tk distribution if missing. Internet access is required for desktop dependencies. Run as your ordinary desktop user.

## Click installation

Download `GhostKeys-2.6.0-receiver-macos-online-setup.pkg` from the [release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0), verify its checksum and open it. Open **GhostKeys Receiver Setup** in Applications to run the online installer. Alternatively extract the `receiver-macos` setup ZIP and open **Install GhostKeys Receiver.command**. These online setup packages are unsigned; review macOS’s approval prompt for this known download. Do not disable Gatekeeper globally.

## Terminal installation

```sh
git clone --branch receiver-macos --single-branch --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-receiver-macos
cd ghostkeys-receiver-macos
./install.sh
```

Open **GhostKeys Receiver** in Applications or its Desktop alias. If `/Applications` is not writable, the installer uses your Applications folder. Keep the installed Python/source paths stable for updates and permission identity.

## Permissions and first run

Enable System Settings → General → Sharing → Remote Login for the intended account. Grant Accessibility to the receiver’s actual Python/GUI runtime under Privacy & Security → Accessibility, then restart Receiver. Keep that runtime path stable. Allow local network access if prompted; do not expose its loopback Receiver Port publicly.

## Upgrade and recovery

Back up settings and verify checksums before installing. In-place official updates preserve application identity and credentials. Do not uninstall to fix ordinary network errors. Public GitHub downloads require no token. Keep SSH/private signing keys outside the repository. If an old desktop updater refuses local edits, run the fresh role click installer once; it uses a new source cache and preserves your edited checkout. See [known issues](KNOWN_ISSUES.md).

## Controls, profiles and offline help

[Candidate controls and connection profiles](CONTROLS_AND_PROFILES.md) · [Help knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Keyboard shortcuts](SHORTCUTS.md) · [Metrics and privacy](googleanaytics.md).

These controls are included in 2.6.0. Use this role’s download and installation instructions; review platform-specific permissions and verification limits before typing.

## Version 2.6.0 changes

Version 2.6.0 includes the fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). [Historical candidate evidence](CROSS_PLATFORM_VALIDATION.md) retains its original dates and scope; consult the 2.6.0 release records for final CI, signing and package verification. Physical-platform limits are explicit in the release notes.

### Installing version 2.6.0

Download the role-specific setup from [Downloads](DOWNLOADS.md), verify SHA256SUMS.txt, then use the click installer or documented terminal installation above. Desktop packages install their online dependencies; macOS setup PKGs are unsigned online bootstrap packages. Preserve the extracted source folder when required for future updates. `prepare_candidate.py` remains an optional developer snapshot tool, not the stable installer.
