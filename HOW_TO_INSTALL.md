# Install GhostKeys Receiver on Windows

**Historical hardware evidence: iOS Sender and Receiver 2.5.1 passed the documented exact-text workflows on 11 December 2026. The 2.6.0 release preserves that logic; no fresh physical-device pass is implied.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

**Complete guide:** [installation, permissions, connection, usage and troubleshooting](INSTRUCTIONS.md) · [all ten builds](BUILD_GUIDE.md).

Version **2.6.0** · branch `receiver-windows` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0)

## Requirements

Windows 10/11 with a graphical session, Git, Python 3.11+ with Tcl/Tk/venv and Internet access. Administrator approval may be required to install prerequisites/SSH. Everyday GhostKeys use runs as your desktop user.

## Click installation

Download `GhostKeys-2.6.0-receiver-windows-setup.zip` from the [release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.6.0), verify SHA256SUMS.txt, extract it and double-click **Install GhostKeys Receiver.cmd**. The bootstrap clones a fresh source cache, preserves older edited checkouts and requests elevation for setup. It creates Desktop/Start Menu shortcuts. It is a script/source installer, not a signed EXE/MSI or offline bundle.

## PowerShell installation

```powershell
git clone --branch receiver-windows --single-branch --depth 1 https://github.com/indipranisha/GhostKeys.git ghostkeys-receiver-windows
cd ghostkeys-receiver-windows
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
```

The execution-policy option applies only to this installer process; leave the global policy intact. If installing as another administrator account, return to the intended desktop account for the per-user launcher and credentials. Launch **GhostKeys Receiver** from Start/Desktop.

## Permissions and first run

Install/enable Windows OpenSSH Server, start sshd and allow its SSH port only on the intended private network. Run Receiver in the unlocked interactive desktop. Windows secure/UAC desktops and some elevated apps reject normal-user input; do not solve this by permanently running the app elevated.

## Upgrade and recovery

Back up settings and verify checksums before installing. In-place official updates preserve application identity and credentials. Do not uninstall to fix ordinary network errors. Public GitHub downloads require no token. Keep SSH/private signing keys outside the repository. If an old desktop updater refuses local edits, run the fresh role click installer once; it uses a new source cache and preserves your edited checkout. See [known issues](KNOWN_ISSUES.md).

## Controls, profiles and offline help

[Candidate controls and connection profiles](CONTROLS_AND_PROFILES.md) · [Help knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Keyboard shortcuts](SHORTCUTS.md) · [Metrics and privacy](googleanaytics.md).

These controls are included in 2.6.0. Use this role’s download and installation instructions; review platform-specific permissions and verification limits before typing.

## Version 2.6.0 changes

Version 2.6.0 includes the fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). [Historical candidate evidence](CROSS_PLATFORM_VALIDATION.md) retains its original dates and scope; consult the 2.6.0 release records for final CI, signing and package verification. Physical-platform limits are explicit in the release notes.

### Installing version 2.6.0

Download the role-specific setup from [Downloads](DOWNLOADS.md), verify SHA256SUMS.txt, then use the click installer or documented terminal installation above. Desktop packages install their online dependencies; macOS setup PKGs are unsigned online bootstrap packages. Preserve the extracted source folder when required for future updates. `prepare_candidate.py` remains an optional developer snapshot tool, not the stable installer.
