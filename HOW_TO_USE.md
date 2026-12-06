# Use Android receiver

Follow [embedded SSH setup](EMBEDDED_SSH.md) to configure an app-specific SSH username/password, choose a port and Start SSH. Keep notifications and applicable Local Network access enabled. Enter the phone's Wi-Fi IP, configured login/SSH port, receiver port and separate token in your sender. Verify the host-key fingerprint.

Enable/select the correct GhostKeys keyboard, arm the receiver and focus a supported text editor. Start a short test containing repeated spaces and Return. Existing sender typing speed, pauses/humanisation, session acknowledgements and corrected-key behaviour are unchanged.

Closing the receiver window leaves the explicitly started SSH foreground service running. **Stop SSH** or the notification's **Stop** closes it. SSH state and keyboard arming are independent; stopping SSH does not disarm. A process kill resets in-memory arming; saved account/token/host key survive normal signed updates.

The server provides tunnelling to GhostKeys only. It cannot execute Android shell commands or access your files through SSH. Do not open its port on an Internet router. Physical phone/OEM background restrictions remain documented in [known issues](KNOWN_ISSUES.md).

## Humanised batch mode

Update both role branches and reconnect to negotiate receiver-paced jobs. In the sender, use the Batch tab to choose Character or Batch and 2–64 characters. Humanise remains active but read-only in Batch mode. See [BATCH_PROTOCOL.md](BATCH_PROTOCOL.md). [iOS hardware testing is outstanding](IOS_HARDWARE_TESTING.md).
