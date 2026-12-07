# How to install

See [README](README.md) for this role’s platform requirements and installation commands. See [installation instructions](INSTALLATION.md). Use the matching role branch. Public source downloads require no GitHub token.

Download the matching source archive from GitHub Releases and follow the role installer instructions. Configure SSH separately and grant input permission only to the receiver.

## Humanised batch mode

Update both role branches and reconnect to negotiate receiver-paced jobs. In the sender, use the Batch tab to choose Character or Batch and 2–64 characters. Humanise remains active but read-only in Batch mode. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). [iOS hardware testing is outstanding](IOS_HARDWARE_TESTING.md).

## Repair an update blocked by a dirty checkout

Quit GhostKeys, then run this one-command bootstrap. It creates a fresh official source checkout and keeps your old checkout, app settings and stored credentials. The installer may request your normal Debian administrator permission.

```sh
task_setup=$(mktemp) && curl -fsSL "https://raw.githubusercontent.com/indipranisha/GhostKeys/sender-linux/Install%20GhostKeys%20Sender.sh" -o "$task_setup" && bash "$task_setup"
```

Future About → Update operations use the isolated snapshot updater. No GitHub token is required.
