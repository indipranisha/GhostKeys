# Install GhostKeys Receiver on Windows

**Complete guide:** [installation, permissions, connection, usage and troubleshooting](INSTRUCTIONS.md) · [all ten builds](BUILD_GUIDE.md).

Version **2.5.0** · branch `receiver-windows` · [release downloads](https://github.com/indipranisha/GhostKeys/releases/tag/v2.5.0)

## Requirements

Windows 10/11 with a graphical session, Git, Python 3.11+ with Tcl/Tk/venv and Internet access. Administrator approval may be required to install prerequisites/SSH. Everyday GhostKeys use runs as your desktop user.

## Click installation

Download `GhostKeys-2.5.0-receiver-windows-setup.zip` from the [release](https://github.com/indipranisha/GhostKeys/releases/tag/v2.5.0), verify SHA256SUMS.txt, extract it and double-click **Install GhostKeys Receiver.cmd**. The bootstrap clones a fresh source cache, preserves older edited checkouts and requests elevation for setup. It creates Desktop/Start Menu shortcuts. It is a script/source installer, not a signed EXE/MSI or offline bundle.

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

## Candidate controls, profiles and offline help

[Candidate controls and connection profiles](CONTROLS_AND_PROFILES.md) · [Help knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Keyboard shortcuts](SHORTCUTS.md) · [Metrics and privacy](googleanaytics.md).

This candidate remains unpublished pending cross-platform validation. Existing installation instructions continue to describe the published release.

## Unpublished cross-platform candidate

The local 10 December 2026 candidate includes the parity fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). Its version metadata remains 2.5.0; it is not the published 2.5.0 build. See [validation and remaining release gates](CROSS_PLATFORM_VALIDATION.md). No stable release is published until cross-platform acceptance is complete.

### Installing this local candidate

Run `python3 prepare_candidate.py OUTPUT_FOLDER` from this role checkout to prepare the unpublished ZIP. Extract the ZIP before opening `Install Candidate.cmd`. Use Run as administrator for the Receiver. The CMD/PowerShell installer requires the documented Python and Git prerequisites; it is not a signed EXE/MSI. Read [the candidate report](PARITY_FIXES_AND_TESTING.md) before installation. The application remains an unpublished candidate, and its public updater will not offer these local changes.
