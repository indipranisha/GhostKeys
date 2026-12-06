# Android receiver known issues — 2.2.0 stable

- The built-in SSH server removes the Termux prerequisite; optional legacy external-SSH use remains compatible with the loopback backend.
- Default SSH port 8022 can conflict with an existing Termux SSH server. Use another port during migration.
- The embedded server has a different host key from Termux. Verify it; do not bypass changed-key warnings. Uninstalling or clearing app data removes the account and host identity.
- Notifications and applicable Local Network permission must be allowed before Start SSH. Android 17 phone permissions are distinct from Android 12/16 emulator coverage.
- Android/OEM power management can still suspend or stop network activity. A foreground notification is not a universal battery exemption. There is no automatic boot/process-death restart.
- Select GhostKeys and focus a supported text field to type. Secure surfaces and apps that reject third-party keyboards are unsupported. Hiding/unbinding the keyboard invalidates the typing session but preserves arming.
- SSH deliberately has no shell, commands, file transfer or generic forwarding. Plain interactive `ssh` is expected to reject a shell; use the sender or `ssh -N` for tunnelling.
- The isolated Preview package uses separate credentials/token/host key and Receiver Port 8766; it does not import or replace the existing receiver. Regular stable receiver uses 8765 by default.
- Earlier debug-signed test packages may need removal before an owner-signed APK can be installed, losing only that receiver's local data. Do not uninstall the sender to address a receiver signature error.
- Physical-phone SSH, foreground lifecycle and typing acceptance are reported separately in TEST_REPORT.md. Do not assume emulator tests establish every phone's radio, battery or keyboard behaviour.

## UI review update (2.2.1)

Android may switch the selected keyboard during an APK update. If Receiver shows Unavailable, open header Settings → Choose and select GhostKeys again, then focus a supported text field. The SSH account/token remain saved. Start SSH explicitly after an update if stopped.
