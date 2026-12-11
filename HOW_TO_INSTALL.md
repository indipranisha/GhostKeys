# Installation and permissions

Python **3.11+** and Git are prerequisites. Python 3.11/3.13 are the CI targets. Use a virtual environment or the included installer; do not install into an OS-managed Python with sudo pip. These are CLI development branches, not signed native applications or a new stable release.

## One-command package installation

Once Python and Git are available, install the chosen role:

```sh
python -m pip install "git+https://github.com/indipranisha/GhostKeys.git@cli-receiver"
```

Use `python3.13` on systems where `python` is not Python 3.11+, or `py -3.13` on Windows. On externally managed Linux Python, use the source installer below instead. `pipx install "git+https://github.com/indipranisha/GhostKeys.git@cli-receiver"` is another option if pipx is already installed. OS input/clipboard prerequisites still apply.

## Source installation with a private environment and launcher

```sh
git clone --depth 1 --branch cli-receiver --single-branch https://github.com/indipranisha/GhostKeys.git GhostKeys-CLI-receiver
cd GhostKeys-CLI-receiver
python3.13 install.py
```

Windows: run `py -3.13 install.py`. The installer creates a per-role virtual environment, installs dependencies and prints the launcher path. macOS/Linux launchers go in `~/.local/bin`; Windows launchers go in `%LOCALAPPDATA%\GhostKeys\bin`. Add that directory to PATH or use the printed full path. Keep the checkout for source updates. `install.py --dry-run` shows the plan without installing anything. `--prefix` selects a dedicated environment directory and `--launcher-dir` selects a launcher directory; unrelated existing directories/launchers are preserved.

## macOS

Install Python 3.11+ and Git using your trusted package source. Conditional dependencies include PyObjC Cocoa, Quartz and ApplicationServices only for the Receiver. The Sender does not need Accessibility permission.

For a Receiver, System Settings → Privacy & Security → Accessibility: allow the terminal/runtime that actually launches this Python receiver, then quit and reopen it. Run `ghostkeys-receiver doctor` from that same environment. A receiver needs an unlocked interactive desktop and a normal editable destination; it cannot bypass secure login surfaces. The CLI does not require Screen Recording.

To accept Network senders, enable **Remote Login** under System Settings → General → Sharing, restricted to your intended OS account. The SSH username/password or key belongs to that Mac account. Use `whoami` for the username. No GhostKeys command creates or recovers your OS password.

## Windows

Install Python 3.11+ with its launcher and Git. Use PowerShell/CMD as your regular user to install and run GhostKeys. The Receiver uses native `SendInput`; no pyautogui/Tk dependency is required. It needs the interactive desktop session, and Windows UIPI prevents input into higher-integrity/elevated apps and secure desktops. Do not run everything as Administrator to bypass this. See [Microsoft SendInput/UIPI requirements](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput).

For an SSH destination, an administrator can install/start Microsoft's OpenSSH Server optional feature:

```powershell
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic
```

Verify the actual SSH port and allow it only on the intended trusted network. Use the Windows account SSH login and a properly secured key/password. This is separate from the Receiver token. Configuration is under the user's `%APPDATA%\ghostkeys-cli`; verify the directory ACL restricts access to the intended user, Administrators and SYSTEM. Receiver tokens must never be put in shared folders. Existing OS-account credentials are managed by Windows, not GhostKeys.

## Linux (including Debian)

The Sender works in a terminal without X11; clipboard commands need a desktop clipboard helper. The Receiver currently requires **X11**, the same user's desktop session, a valid DISPLAY/XAUTHORITY and `xdotool`. Wayland and an SSH-only machine without a display are not supported Receiver targets. `run --headless` means no command prompt; it does not remove desktop/input requirements.

Debian/Ubuntu example prerequisites:

```sh
sudo apt update
sudo apt install python3-venv python3-pip git openssh-server xdotool xclip
```

Use a Python version >=3.11 for `install.py`. Other distributions use their package manager equivalents. A Sender on Wayland can use `wl-clipboard` where pyperclip supports it. Run the Receiver from the target user's **X11 desktop terminal**, not as root or an SSH daemon/system service. `doctor` reports session/backend readiness. Never add blanket root input privileges to force Wayland support.

## SSH and firewall setup

The Receiver HTTP listener binds **127.0.0.1 only**. Do not expose its port to the LAN or internet. Remote senders reach it through the OS SSH service. Restrict SSH forwarding to the required account and `127.0.0.1:RECEIVER_PORT` using your OpenSSH policy (`AllowTcpForwarding local`, `PermitOpen 127.0.0.1:8765`, `GatewayPorts no` where appropriate). Inspect existing policy before editing it; do not enable unrestricted forwarding to troubleshoot. Firewall access is needed for SSH, not for the loopback Receiver HTTP port.

Verify a new host key through a trusted channel. On Unix receivers, `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub -E sha256` prints one server fingerprint; use the fingerprint of the actual negotiated host key. The Sender either recognizes a pinned key or asks you to type the full SHA256 fingerprint. For automation supply the independently verified value with `--host-fingerprint`; there is no accept-any-host switch. Changed known keys fail closed.

## Optional clipboard, protected secrets and QR images

- Secrets are prompted with hidden input, supplied through a protected token file/environment, or saved with `configure --remember` using an approved OS keyring backend (Keychain, Windows vault, Secret Service/KWallet/libsecret). A locked/missing headless keyring fails explicitly; there is no plaintext fallback. Endpoints/aliases and timing are JSON metadata; they never contain passwords/tokens.
- Token display, clipboard copy and pairing QR exports are deliberate secret disclosures. Share privately. A clipboard helper may require X11/Wayland access, and clipboard managers may retain copies.
- QR export (terminal or PNG) is included. JSON pairing import is included. Optional PNG/image decoding needs `python -m pip install ".[qr-image]"` from a source checkout plus zbar where required (`brew install zbar` / Debian `libzbar0`; Windows wheel support varies). There is no CLI camera scanner. Manual configuration always works.
- No GitHub token or user analytics enrollment is required. Interactive sessions make one best-effort background commit-update check. Set `GHOSTKEYS_NO_UPDATE_CHECK=1` to disable it. Offline/rate-limited checks do not interrupt typing. No text, credentials or usage telemetry is sent to Analytics.
