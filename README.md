# SSH HID Keyboard

Choose one sender branch and one receiver branch. Install each branch on its own machine; the applications communicate through an SSH tunnel over the network.

| Role | Branch | Supported machine |
| --- | --- | --- |
| Sender | [sender-windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-windows) | Windows |
| Sender | [sender-linux](https://github.com/indipranisha/ssh-hid-keyboard/tree/sender-linux) | Linux |
| Receiver | [receiver-windows](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-windows) | Windows |
| Receiver | [receiver-macos](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-macos) | macOS |
| Receiver | [receiver-linux](https://github.com/indipranisha/ssh-hid-keyboard/tree/receiver-linux) | Linux X11 |

The receiver runs a local listener and must be armed on its machine. The sender opens an SSH tunnel to the receiver's SSH server, then sends characters through the tunnel. The sender and receiver have separate session tokens and Stop controls. The `master` branch is the development source and branch index; install from a role branch.

Current version: **0.8**. See [CHANGELOG.md](CHANGELOG.md) for release notes.

Choose the sender platform: [Linux branch](https://github.com/indipranisha/ssh-hid-keyboard/tree/linux) or [Windows branch](https://github.com/indipranisha/ssh-hid-keyboard/tree/windows). Each branch starts with its own installation steps. The Mac receiver is included in both. The `master` branch contains the shared source and cross-platform tests.

**Suggested product name: KeyBridge SSH.** The repository/project name is SSH HID Keyboard; KeyBridge SSH is the shorter user-facing product name.

A small Python/Tk sender for Windows or Linux sends pasted text to a Mac receiver through an encrypted SSH tunnel over Wi-Fi or Ethernet. The Mac's physical keyboard continues to work. No clipboard paste is used on the Mac: spaces produce Space key-down/up events, line breaks produce Return key-down/up events, and other characters use Quartz Unicode keyboard events.

## Preflight setup and requirements

Read [REQUIREMENTS.md](REQUIREMENTS.md). On an installed Debian/Ubuntu system, run this before installing the application:

```sh
sudo true && ./setup.sh --install
```

The Linux setup inventories wired, wireless and USB network hardware; installs the base packages in `requirements-linux.txt`; selects common Broadcom, Intel, Realtek or Atheros firmware/driver packages; and validates Python, Tk, SSH, interfaces, routing, DNS and HTTPS. Use `./setup.sh --check` for a read-only validation afterward.

On Windows, open PowerShell as Administrator and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\setup.ps1 -Mode Install
```

Use `.\setup.ps1 -Mode Check` for validation. The Windows setup uses Plug and Play, Windows capabilities, WinGet and signed drivers offered by Windows Update. It does not guess a vendor download from a device name.

The setup cannot run inside Debian's 64 MB installer environment and cannot download a missing Wi-Fi driver without any connection. For a MacBook Air 2017, first complete Debian installation using temporary USB phone tethering or an Ethernet adapter. Then run setup to install the internal Broadcom Wi-Fi driver.

## USB feasibility first

A normal cable between two laptop USB host ports does **not** turn Linux into a USB HID keyboard. Linux HID gadget mode requires a USB device controller (UDC), a physical port wired for peripheral/device mode, a compatible kernel driver and gadget configuration. Most laptop ports are host-only. USB-C is a connector shape; it does not guarantee peripheral mode or HID gadget capability. USB-B is the roughly square peripheral connector often found on printers; laptops more commonly have rectangular USB-A or oval USB-C. Check the actual connector and machine documentation. An adapter changes connector compatibility, not the controller's capabilities. Do not use a passive USB-A-to-A cable between hosts.

On Linux, `ls /sys/class/udc` lists registered device controllers. An empty directory means no controller is currently exposed; it can also reflect missing drivers. A populated directory is evidence of a controller, but you must still verify port wiring and device-role support in the hardware documentation. Without that evidence, do not assume gadget mode will work. A supported gadget board, such as an appropriately configured Raspberry Pi Zero connected through its USB data port, is a separate hardware architecture; this application implements the LAN receiver approach only.

Authoritative references:
- [Linux USB Gadget API — peripheral controller requirements](https://www.kernel.org/doc/html/latest/driver-api/usb/gadget.html)
- [Linux HID gadget driver](https://docs.kernel.org/usb/gadget_hid.html)
- [Apple: allow accessibility apps to access your Mac](https://support.apple.com/en-ie/guide/mac-help/mh43185/27/mac/27)

## Single-command installation (Linux or Mac)

Prerequisite: install GitHub CLI (`gh`) and Git, and run `gh auth login` using an account with access to this **private** repository. On Mac, have Homebrew or Python 3.10+ with Tk installed. Then run the same command on each machine:

```sh
(b=$(mktemp -d) && trap 'rm -rf "$b"' EXIT && gh repo clone indipranisha/ssh-hid-keyboard "$b/source" -- --depth 1 && bash "$b/source/install.sh")
```

The installer detects the OS. On Ubuntu/Debian it installs Python, Tk, venv and SSH with apt (sudo may prompt). On Mac it uses an existing Tk-enabled Python, or installs [Python 3.13 and Tk through Homebrew](https://formulae.brew.sh/formula/python-tk@3.13) if needed, then installs the receiver dependencies in a private virtual environment. Other Linux distributions need Python 3.10+, Tk, venv and SSH installed beforehand.

### Windows sender installation

Clone the private repository, open PowerShell as Administrator in its folder, and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install.ps1
```

If GitHub CLI is authenticated, the complete private-repository install can be started from an Administrator PowerShell window with:

```powershell
$d = Join-Path $env:TEMP "ssh-hid-keyboard-$([guid]::NewGuid())"; gh repo clone indipranisha/ssh-hid-keyboard $d -- --depth 1; Set-ExecutionPolicy -Scope Process Bypass -Force; & (Join-Path $d 'install.ps1')
```

The launcher is installed under `%LOCALAPPDATA%\Programs\SSH HID Keyboard\bin`. A new terminal can launch it with `ssh-hid-keyboard`.

It installs the app under `~/.local/share/ssh-hid-keyboard` and a launcher at `~/.local/bin/ssh-hid-keyboard`. Launch on either computer with:

```sh
~/.local/bin/ssh-hid-keyboard
```

If `~/.local/bin` is in your PATH, `ssh-hid-keyboard` is enough. Repeating the installation command updates the application files. This does not create the SSH tunnel, enable Remote Login or grant Mac Accessibility permission; follow the connection steps below. Private-repository authentication is required on each machine; an unauthenticated raw download link will not work.

To uninstall, remove `~/.local/share/ssh-hid-keyboard` and `~/.local/bin/ssh-hid-keyboard`. Disable Remote Login separately if no longer needed.

## Manual installation

Copy this directory to **both** computers. Use Python 3.10 or newer.

### Linux sender (Ubuntu/Debian)

```sh
sudo apt install python3 python3-tk openssh-client
python3 linux_sender.py
```

Other distributions: install their Python 3, Tk bindings and OpenSSH client packages. No Python package dependencies are needed on Linux.

### Mac

Install a Python distribution with working Tk support, such as the python.org macOS installer. Verify with `python3 -m tkinter`; a small window should open. Then, in this directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-mac.txt
.venv/bin/python mac_receiver.py
```

In System Settings → Privacy & Security → Accessibility, grant access to the process running the receiver (the Python application or terminal, depending on your installation). If it is not listed, add the appropriate executable/application. Restart the receiver after changing permissions. The receiver refuses to start a typing session without Accessibility trust. Full Disk Access is not needed.

Enable **Remote Login** on the Mac in System Settings → General → Sharing, allowing only your chosen account. Note the Mac's LAN address and account short name. Use an SSH key if available; passwords also work through SSH's own prompt. Both computers must be able to reach one another over the network.

On Linux, leave this command running in its own terminal:

```sh
ssh -N -T -o ExitOnForwardFailure=yes -o ServerAliveInterval=10 -o ServerAliveCountMax=2 -L 127.0.0.1:8765:127.0.0.1:8765 YOUR_MAC_USER@YOUR_MAC_LAN_ADDRESS
```

Replace the two uppercase placeholders. Verify the Mac's SSH host key on the first connection. The app receiver binds only to Mac loopback; do not expose its port to the LAN. SSH encrypts both text and the session token. There is no direct HTTP LAN mode. If port 8765 is occupied, choose a different Linux local port and enter it in the GUI; if changing the Mac port, pass `--port NUMBER` to the receiver and change the right-hand forwarding port too.

## Typing

1. Open a blank plain-text document on the Mac for an initial test. Disable automatic indentation, smart quotes, text replacement and formatting if literal output is important.
2. Copy the random session token displayed by the Mac receiver into the Linux GUI. It changes on every receiver restart. Keep it private.
3. Paste text into the Linux text area. Leading/trailing spaces, repeated spaces, blank lines and a final newline are retained. Windows CRLF and standalone CR line endings become Return keystrokes. Tabs and other control characters are rejected explicitly.
4. Set WPM (1–300), pause interval and pause bounds. Defaults: 60 WPM, one uniformly random 1–2 second pause after each 40 characters. The interval counts all characters including spaces and line breaks; 0 disables extra pauses. Durations are configurable from 0–30 seconds.
5. Click **Arm for 10 minutes** on the Mac, then **Start** on Linux. During the countdown (default 5 seconds), focus the destination text field on the Mac. At countdown completion the receiver locks to the focused application's process.
6. Watch the result. **Stop** on Linux cancels further sending; **STOP / Disarm** on the Mac revokes the session. Hold **Escape on the Mac** until typing stops, or press Escape while the Linux GUI has focus. A Mac GUI timer also checks Escape every 50 ms. Switching to another Mac application stops the session before the next character. Re-arm locally before each run.

WPM means five Unicode code points per word: the base delay is `60 / (5 × WPM)` seconds per character. Random pauses and network round trips add time, so observed throughput will be lower. There is no extra pause after the final character. This is a pacing tool, not a hard real-time typing scheduler.

## Safety and practical limits

- The Mac must be locally armed. Arming expires after ten minutes even during a run. Only one session can start per arming.
- No pasted text is stored by the app or written to request logs. Text remains in the Linux GUI and process memory. The session token protects the loopback service from unauthenticated requests; trusted local processes with access to the token can control it while armed.
- The sender snapshots text/settings when Start is pressed. Editing the text area during a run affects the next run only.
- Stop can leave one already-in-flight character emitted; it cannot undo text. Network calls have a two-second timeout. There are no retries because a lost acknowledgement could otherwise duplicate a character. After a failure, inspect the destination and manually prepare any remaining text.
- Focus locking checks the application, **not** the exact window or field. Moving to another field in the same app can redirect text. A focus change can also race with an event. Do not leave typing unattended or aim it at a terminal, chat send box, password field or destructive command prompt. Return may submit a form or send a message.
- Avoid holding Command, Control, Option or Shift while typing. The receiver clears synthetic event modifier flags, but physical keyboard activity can still interfere. Escape is polled rather than registered as an OS global shortcut; very short taps can be missed. The Mac Stop button and closing the receiver provide additional controls.
- Events preserve intended spaces and Returns; the receiving app controls their result. Editors may auto-indent, normalize whitespace or intercept Return. Secure input fields and some apps reject synthetic events. Unicode uses Quartz Unicode events, not hardware scan codes for each non-whitespace character; complex scripts and emoji need testing in your target app.
- This is source software, not a signed/notarized Mac app. Dependency installation requires internet access. Remote Login can be disabled again when finished.

## Verification

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

Tests cover exact whitespace/Unicode event sequencing through a fake backend, timing, invalid input, local arming, expiry, focus change, Escape, authentication and HTTP stop. They do not establish that your Mac applications accept Quartz events. Run a real two-machine smoke test in a plain-text editor, including `  a`, consecutive blank lines, a trailing space, a final newline and an emoji. Check Stop, focus change and ten-minute expiry before routine use.
