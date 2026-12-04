# Installation

Choose one sender and one receiver role branch. Desktop terminal installers and role-specific permissions are documented in each branch's `INSTALLATION.md`. The installer creates a clickable application-menu/Desktop shortcut for daily launch.

| Role | Branch | Current installation |
| --- | --- | --- |
| Android sender | `sender-android` | Production-signed APK from a published release; Android 12+ for the current source |
| Linux sender | `sender-linux` | Git clone plus `./install.sh` |
| Windows sender | `sender-windows` | Git clone plus `install.ps1` |
| macOS receiver | `receiver-macos` | Git clone plus `./install.sh`; Accessibility and Remote Login required |
| Linux receiver | `receiver-linux` | Git clone plus `./install.sh`; X11 and SSH server required |
| Windows receiver | `receiver-windows` | Git clone plus `install.ps1`; SSH server required |

Signed click-to-install desktop packages have not yet cleared signing and native install/upgrade gates. Do not present source archives as tested installers. Public Git clone requires no GitHub token. Verify downloaded releases and checksums before installing.
