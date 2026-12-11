# How to use GhostKeys CLI

## Receiver quick start

```sh
ghostkeys-receiver doctor
ghostkeys-receiver configure receiver_port=8765 username=YOUR_OS_SSH_USER
ghostkeys-receiver run
```

Inside its console use `token copy` or `pairing --ip YOUR_LAN_IPV4 --qr` privately, then `arm` when ready. Keep the target field open/focused; the Sender countdown gives you time to switch. The OS SSH server is a separate prerequisite. For an unattended console use `run --headless`; it still requires the Receiver's interactive desktop. Configure the Sender to request arming explicitly.

## Pairing and safe first send

1. Start the Receiver in its logged-in desktop session and keep its token private. Start/verify that machine's OS SSH server separately.
2. Configure the Sender with the Receiver machine's reachable address, SSH port/account and loopback Receiver Port. Sender Local Port can stay 0. Verify the SSH host key independently.
3. Use prompts/secure storage/private environment for the token and SSH secret, or import a compatible private pairing JSON/QR image. QR v1 does not include a password or ports.
4. Focus a blank disposable field on the Receiver, Arm, and send a short test with a countdown. Verify exact spaces, newlines and Unicode before sending valuable text.
5. Pause/Resume only the current live session. Stop/Disarm on uncertainty. Inspect the target before an explicit restart; never replay a lost acknowledgement automatically.
6. Quit both CLI processes when done. Arming stops on Receiver exit. Protect/delete private pairing and dry-run record files as appropriate.

For all commands, profile management, one-shot stdin operation, rates, QR export and update behavior, see [COMMANDS.md](COMMANDS.md). For permission or reachability failures, use `doctor`, `help CODE` and [KNOWN_ISSUES.md](KNOWN_ISSUES.md).

## Replacing credentials and updating a Git installation

Use `profiles forget ALIAS` to remove the saved secrets for that Sender profile, then `configure --remember` to supply replacements privately. Do not put passwords or tokens into command arguments or Git. Changing the destination requires credentials for the new endpoint; old secrets are never reused across destinations.

For an installation made with a Git URL rather than `install.py`, reinstall the branch to obtain newer commits even while the CLI candidate version remains unchanged. Run the appropriate command inside the environment where the role was installed:

```sh
python -m pip install --upgrade --force-reinstall "git+https://github.com/indipranisha/GhostKeys.git@cli-sender"
# Or, on the Receiver machine:
python -m pip install --upgrade --force-reinstall "git+https://github.com/indipranisha/GhostKeys.git@cli-receiver"
```

Disconnect/stop first and restart the CLI afterward. For a source installation, `update` only accepts the matching clean official branch; rerun `install.py` afterward. Never discard local changes to make an update succeed.
