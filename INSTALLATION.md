# macOS sender installation

1. Install Homebrew (optional), Git, and Python 3.11+ with Tk. The installer uses Homebrew Python/Tk if the selected Python lacks Tk. Internet access is needed for the first dependency installation.
2. Clone the public `sender-macos` role branch and run `./install.sh` as your ordinary user. Keep the checkout for future in-app updates.
3. Double-click **GhostKeys Sender** in Applications or on the Desktop. If macOS asks for approval to open a downloaded app, use Finder's Open action. The sender needs network access, not Accessibility permission.
4. On the destination computer, install the appropriate GhostKeys receiver, enable its SSH service and required input permissions, and launch it in the unlocked desktop session.
5. Configure the receiver IPv4 address, SSH port, SSH username, password or key, receiver token and ports in sender Settings. Confirm the first SSH host fingerprint using a separate trusted channel.

The installer uses `~/.local/share/ghostkeys-sender` and creates `~/.local/bin/ghostkeys-sender`. Keychain stores credentials only when requested. `~/.config/ssh-hid-keyboard/sender.json` contains nonsecret settings; never share the receiver token or password publicly.

If a connection fails, verify IP reachability, SSH Remote Login, port and TCP forwarding. If GhostKeys reports a token or protocol mismatch, update the receiver and re-copy its token. If the launcher shows an old version, fully quit all sender instances and reopen it. To repair the installation, rerun `./install.sh` from the original checkout; do not delete the Keychain entries or settings unless you intend to reset them.

## Humanised batch upgrade

Update the role-specific sender and receiver from their respective branches and restart/reconnect both. Choose Batch in typing preferences, then set 2–64 characters. Configure Humanise in Character mode before switching to Batch; the values remain active. See [protocol and usage](BATCH_PROTOCOL.md) and [iOS hardware status](IOS_HARDWARE_TESTING.md).
