# Install GhostKeys Receiver on macOS

**Complete guide:** [installation, permissions, connection, usage and troubleshooting](INSTRUCTIONS.md) · [all ten builds](BUILD_GUIDE.md).

Version **2.5.0** · branch `receiver-macos` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.5.0)

## Requirements

macOS with Git and Python 3.11+ including Tk/venv. The installer can use an existing Homebrew Python/Tk; install Homebrew or a Python/Tk distribution if missing. Internet access is required for desktop dependencies. Run as your ordinary desktop user.

## Click installation

Download `GhostKeys-2.5.0-receiver-macos-online-setup.pkg` from the [release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.5.0), verify its checksum and open it. Open **GhostKeys Receiver Setup** in Applications to run the online installer. Alternatively extract the `receiver-macos` setup ZIP and open **Install GhostKeys Receiver.command**. These online setup packages are unsigned; review macOS’s approval prompt for this known download. Do not disable Gatekeeper globally.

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

## Candidate controls, profiles and offline help

[Candidate controls and connection profiles](CONTROLS_AND_PROFILES.md) · [Help knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Keyboard shortcuts](SHORTCUTS.md) · [Metrics and privacy](googleanaytics.md).

This candidate remains unpublished pending cross-platform validation. Existing installation instructions continue to describe the published release.

## Unpublished cross-platform candidate

The local 10 December 2026 candidate includes the parity fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). Its version metadata remains 2.5.0; it is not the published 2.5.0 build. See [validation and remaining release gates](CROSS_PLATFORM_VALIDATION.md). No stable release is published until cross-platform acceptance is complete.

### Installing this local candidate

Run `python3 prepare_candidate.py OUTPUT_FOLDER` from this role checkout to prepare the unpublished ZIP and unsigned setup PKG. Extract the ZIP and double-click `Install Candidate.command`, or install the unsigned PKG and open its GhostKeys Receiver Candidate Setup app from Applications. Review the unsigned download before allowing it through normal macOS security controls. The installer preserves the user-owned update source. Read [the candidate report](PARITY_FIXES_AND_TESTING.md) before installation. The application remains an unpublished candidate, and its public updater will not offer these local changes.
