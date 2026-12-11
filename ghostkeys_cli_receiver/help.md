# Command reference

All configuration values use `key=value`. Run `help --all` for the complete bundled offline guide, or `help` / `--help` for the role's exact arguments. Shell commands are parsed with shlex; there is no shell-command execution/eval. Quote paths containing spaces. Connection metadata/acknowledgement summaries are JSON; diagnostics go to stderr. Tokens/passwords are never accepted as plain command-line arguments.

## Sender

`ghostkeys-sender` (or `shell`) opens the terminal console. `Ctrl+C` requests Stop; `quit`/EOF stops and disconnects. During a send, the console remains responsive.

| Command | Purpose |
| --- | --- |
| `configure host=... username=... ssh_port=22 receiver_port=8765 --alias office` | Validate and save a named destination; no connection is made |
| `configure --remember` | Explicitly save prompted/current credentials in approved OS secure storage |
| `profiles list`, `profiles use office`, `profiles show office`, `profiles forget office`, `profiles delete office` | Aliases, nonsecret settings and protected-secret lifecycle; disconnect before switching |
| `connect`, `disconnect`, `status` | Persistent shell session and actual peer health |
| `arm`, `disarm` | Authenticated Receiver control; color/UI switches are replaced with acknowledged status |
| `load file.txt`, `paste`, `show`, `show --progress`, `stats` | UTF-8 editor, optional green acknowledged prefix, live counts |
| `select START END`, `select-all`, `copy`, `cut`, `paste`, `undo`, `redo`, `clear` | Unicode-code-point selection and editing; no selection means copy/cut the whole editor; paste appends unless a selection is active |
| `set wpm=100 countdown=3000` | Change draft timing; `save` persists it; `cancel` discards drafts while disconnected |
| `set frequency=40 pause_min=1000 pause_max=2000 random_pauses=on` | Random character intervals vs every N characters; interval 0 disables pauses |
| `set mistakes=on mistake_rate=2` | Introduce wrong ASCII letters, Backspace, correct letter |
| `set typing_mode=batch batch_size=16` | Receiver-paced batches, 2–128 characters; `typing_mode=char` selects legacy Character mode |
| `send`, `send --arm`, `pause`, `resume`, `stop` | Start/resume the current snapshot; remote arming is explicit with `--arm` |
| `send --restart` | Explicit whole-editor restart after stopping/uncertain output; inspect the target first |
| `import-pairing file.json` | Import IPv4/username/token into process draft; SSH password/key and ports stay unchanged |
| `save`, then optionally `configure --remember` | Save pairing endpoint metadata; explicitly persist its token only in secure storage |
| `about`, `doctor`, `help GK-TOKEN-1005`, `update --check`, `update` | Identity, prerequisites, organized coded troubleshooting and guarded branch updates |

Timing is validated as WPM 1–800; countdown/pause milliseconds 0–30000; frequency 0–10000; mistake rate 0–100; Min ≤ Max. Batch/Humanise are command settings rather than exclusive screen tabs: configured pauses/mistakes remain active in Batch mode.

For scripting, there is no persistent connection between independent processes. Use `send --file file.txt`, `send --stdin` or `send --clipboard`; these connect, send and disconnect. `--arm` requests arming explicitly. Exit 0 means verified completion; 1 indicates an error/stopped send, 2 an argument error, and 130 interruption. No extra keystrokes are sent on exit. Final acknowledged counts remain available in the JSON summary after disconnect. A one-shot `status` reports this process's disconnected state; use the shell for live status.

Set `GHOSTKEYS_TOKEN_FILE` to a private token file or `GHOSTKEYS_TOKEN` in the process environment; use `GHOSTKEYS_SSH_PASSWORD` if not using an SSH key/agent. Environment variables can be visible to the same user/administrators; prefer prompts or an OS keyring interactively and a private automation environment. Never put secrets in shell history. `--host-fingerprint SHA256:...` is a verified trust pin for a previously unknown host; it never overrides a changed known key. `local_port=0` selects an available loopback tunnel port. Long countdowns/pauses keep the application lease alive with heartbeats.

Counters: Words, Characters, Spaces and punctuation-ended Sentences describe the editor. Transfer bytes/characters/words and B/s, char/s, words/s, char/min, words/min describe Receiver-acknowledged intended text, excluding SSH/HTTP overhead and correction keystrokes. They do not prove a target application saved its document; verify the destination.

## Receiver

`ghostkeys-receiver run` opens a live local management console. It binds loopback only and starts disarmed. `Ctrl+C`, `quit` or EOF shuts it down and disarms. Global Escape also disarms when the native backend can observe it. `run --headless` disables the console, not the need for a logged-in desktop; the authenticated Sender can arm/control it.

| Command | Purpose |
| --- | --- |
| `configure receiver_port=8765 ssh_port=22 username=... --alias office` | Save role-local pairing/listener metadata while stopped; this does not create/change an OS SSH account |
| `profiles list`, `profiles show`, `profiles use office`, `profiles delete office` | Named metadata and per-profile Receiver tokens; quit before changing active profile/listener settings |
| `token show`, `token copy`, `token rotate` | Explicit disclosure/copy or atomic replacement; live shell rotation invalidates previous clients without silently disarming |
| `pairing --ip 192.0.2.10 --username user --output pairing.json` | Private compatible pairing JSON; protect/share it as a credential |
| `pairing --ip 192.0.2.10 --qr`, `pairing --ip 192.0.2.10 --qr --output pairing.png` | Terminal QR or PNG; token is intentionally visible to the scanner |
| `arm`, `disarm`, `status` | Local controls and peer OS/architecture/version plus connection/transfer details |
| `stop` | End active typing while retaining arming; `disarm` also changes arming |
| `disconnect` | Revoke the current owner/session while retaining arming |
| `doctor`, `about`, `help CODE`, `update --check` | Input readiness, product info and coded diagnosis |
| `update` | Only while the Receiver is stopped; no dirty-source overwrite |

`run --port N` temporarily overrides the listener. `--port 0` selects an available test port. Offline token rotation is blocked while a Receiver owns the configuration lock; use the live shell or stop it. `run --dry-run --record-file private-test.txt` is an explicit recording fixture, **not actual typing**. It never emits OS keys; recorded contents are sensitive and require explicit opt-in. Normal receivers never log target text. For production, omit both flags.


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


# Known issues and supported limits

- **No universal "flawless" guarantee:** Windows, macOS and Linux have different input/security rules. Current measured coverage is in [TEST_REPORT.md](TEST_REPORT.md). CI recording/protocol tests are not native target-text or hardware certification.
- macOS Receiver needs Accessibility permission for the launching terminal/runtime and an unlocked editable target. Windows Receiver needs the interactive desktop; input into elevated/UIPI-protected applications, UAC/secure login screens is restricted. Linux Receiver currently supports **X11 only**, not Wayland or a displayless SSH session. Sender has no input-injection requirement.
- Input depends on target application behavior and keyboard/layout support. Autocorrect, smart punctuation, hotkeys and physical keys held down can transform output. Test a disposable plain text field first. Focus is checked per session/key; changing the target ends the session. Do not switch windows or type physically during playback.
- Text files are UTF-8. CRLF/CR line endings normalize to Return/newline; literal spaces and blank/trailing lines are preserved. Tabs, ASCII controls and DEL are rejected rather than silently replaced. Humanise corrected mistakes apply to ASCII letters only. Editor limit is 4 MiB; undo history is bounded.
- WPM uses the conventional **five characters per word**, not natural-language word tokenization. 800 WPM is a configurable ceiling, not a throughput guarantee. Pauses, corrections, network/backend latency and target apps can slow typing.
- Batch size 2–128 defaults to 16. Older compatible peers without the extended capability negotiate 64. Receivers without humanised batch support require Character mode or an update. Character mode acknowledges each operation; Batch mode applies timing on the Receiver. No automatic retries/replay occur after an uncertain acknowledgement.
- Pause/resume is within the current live session only. Stop/disconnect/quit ends it. After lost acknowledgement or focus change inspect the destination; explicit `send --restart` restarts the entire editor, not an automatically inferred suffix. Edits are blocked during playback. Stop/Disarm are cooperative; a key/correction/native call already in progress can complete before cancellation is observed.
- Receiver starts disarmed; authenticated remote arming is supported. Once armed it stays armed until manual Disarm, Escape, receiver quit or a backend-safety failure. Sender disconnect/lease expiry stops the session but retains arming. Heartbeats run every second; a lost owner expires after five seconds. No zero-latency status guarantee is made.
- Use distinct Sender Local Port and Receiver Port concepts. Sender Local Port defaults to 0 (an available port is selected); Receiver Port normally 8765. Do not run GUI and CLI Receivers on the same port. One Receiver per CLI config directory is enforced. Two peers cannot own the same receiver simultaneously.
- Clipboard operations need OS clipboard access/helpers. SSH credentials use the destination OS account; the CLI Receiver does not bundle/manage an SSH server or expose/recover OS passwords. Sender named secrets are bound to alias + host/port/user so changing destination does not silently reuse them. Receiver tokens are private files for headless use; protect the config directory/Windows ACL.
- Pairing v1 carries IPv4 + SSH username + token only, no password or ports. Match the real SSH/Receiver ports manually. SSH itself may use a resolvable hostname/IPv6; QR v1 remains IPv4-only. Image import is optional and requires zbar; camera scanning is not implemented. Keep terminal QR output unwrapped (widen the terminal) or export PNG.
- CLI update discovery follows its **CLI branch commit**, not the latest GUI release tag. `update` only fast-forwards a clean official source checkout on the correct CLI branch, then asks you to reinstall/restart. It preserves local changes and refuses divergent sources. Wheel/non-checkout installs need an explicit pip upgrade from the chosen branch. No signed auto-install or rollback catalogue is claimed for these new CLI builds.
- No Bluetooth HID, USB HID, firmware/UEFI typing, tray/window UI, system-account provisioning, analytics collection or OS-wide security bypass is included. The existing ten GUI branches and released packages are unchanged.


# Error codes and diagnosis

Run `ghostkeys-receiver help CODE` for a redacted recovery action, or `help --all` for the bundled offline guide. Raw exceptions, secrets and text are excluded.

| Code | Meaning | Recovery |
| --- | --- | --- |
| GK-NET-1001 | Connection unreachable | Check the receiver address, Wi-Fi, VPN local-network rules and SSH port. Test SSH separately before changing credentials. |
| GK-AUTH-1002 | SSH authentication failed | Verify the SSH username and password or key for this destination. Do not share secrets in screenshots. |
| GK-NET-1003 | Forwarding refused | Start the receiver on its configured port. The SSH service must allow forwarding to that loopback port. Do not enable unrestricted forwarding. |
| GK-PORT-1004 | Local port occupied | Stop the other sender or select an unused Local Port. The Receiver Port is a separate destination setting. |
| GK-TOKEN-1005 | Receiver token rejected | Copy the current receiver token privately, save the sender settings, and reconnect. Refreshing a token invalidates old clients. |
| GK-FOCUS-1006 | Typing destination unavailable | Select a disposable editable field. Grant the platform typing permission and check focus before resuming. |
| GK-BATCH-1007 | Uncertain typing acknowledgement | Stop and compare the destination with the acknowledged highlight. Never automatically resend an uncertain batch. |
| GK-UPDATE-1008 | Update blocked | Disconnect and stop typing. Preserve local edits and verify the checkout role. Never discard local changes to force an update. |
| GK-STORE-1009 | Protected storage unavailable | Unlock the OS credential store or install its supported backend. GhostKeys will not save secrets as plaintext. |
| GK-INPUT-1010 | Invalid settings | Use a reachable receiver host. Check whole-number limits: WPM 1–800, batch 2–128, ports 1–65535. Saved preferences are not replaced until Save. |
| GK-PROFILE-1011 | Connection profile unavailable | Use a unique alias. Unlock protected storage, then retry. Removing a profile removes its saved secrets, not an operating-system account. |
| GK-SESSION-1012 | Typing session already active | Stop or disconnect the sender before starting another send. Do not create a second session or replay text. |
| GK-SESSION-1013 | Typing session ended | Stop and inspect the last acknowledged text. Reconnect, reselect the target and arm before explicitly starting a new session. |
| GK-INTERNAL-1099 | Unexpected application error | Stop typing, copy the redacted diagnostic code, and report the platform and reproduction steps. Do not include tokens or text to send. |
| GK-SSH-2003 | SSH host identity not verified | Independently verify the server fingerprint; never accept an unknown/changed key blindly. |
| GK-CLI-2001 | Clipboard unavailable | Use UTF-8 files or stdin, or install/configure the OS clipboard helper. |
| GK-CLI-2002 | Native input backend unavailable | Run in a supported interactive desktop session; Linux Receiver currently requires X11 and xdotool. |
