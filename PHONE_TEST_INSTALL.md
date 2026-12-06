# Android receiver test installation

Use Android 12 or newer. Download `GhostKeys-2.1.2-android-receiver.apk` from the signed receiver candidate release and open it on the phone. Android may require **Install unknown apps** permission for your browser or file manager. This is a production-signed candidate, not a stable distribution or an update to the Android sender. The sender and receiver have separate package IDs. A different receiver test signing certificate may require uninstalling an older receiver test build, which deletes its private token/settings; do not uninstall your sender.

Open GhostKeys Receiver, choose **Enable keyboard**, enable GhostKeys in Android's input-method settings and select it with **Choose keyboard**. No root or Accessibility service is required. Keep GhostKeys selected in a supported focused text field; it starts its loopback listener on receiver port 8765. Copy the receiver token privately. Arm the receiver before sending.

## External SSH server on the same phone

The APK contains the input receiver, not an SSH server. One available option is [Termux from its official supported sources](https://github.com/termux/termux-app#installation). Keep Termux and its optional plugins from one distribution source; do not mix differently signed sources. In Termux:

```sh
pkg update
pkg install openssh
whoami
passwd
sshd -p 8022
ssh-keygen -lf "$PREFIX/etc/ssh/ssh_host_ed25519_key.pub"
```

Choose your SSH password yourself at `passwd`. `whoami` prints the username to enter in the sender. Verify the host-key fingerprint from the last command against the sender's first-connection prompt. The Termux [OpenSSH configuration uses port 8022](https://github.com/termux/termux-packages/blob/master/packages/openssh/sshd_config.patch). No system/root username or port 22 is needed. Keep Termux running and allow its intended background operation through your phone's normal battery settings if Android suspends it. Do not disable SSH host verification or OS security protections.

Put both devices on the same trusted Wi-Fi router. In the sender use the phone's Wi-Fi IPv4 address, SSH port **8022**, Termux username/password, receiver port **8765**, and GhostKeys receiver token. The SSH tunnel reaches `127.0.0.1:8765` on the phone; the receiver port stays private. Test with a disposable text field and a short string containing repeated spaces and line breaks. Do not forward the SSH server from your internet router.

## Troubleshooting and test limits

- **Connection refused:** verify Termux sshd is running on 8022. A refusal at 8765 means GhostKeys Keyboard is not selected/listening or the receiver port differs.
- **No route to host / timeout:** check both Wi-Fi addresses and router client isolation. Some hotspots block device-to-device traffic. A normal router is the previously verified workaround.
- **Token rejected:** use the receiver's current token, not an SSH password. Token refresh disconnects the sender.
- **Session/focus changed:** select GhostKeys and focus the destination again, then start a new send after checking the text already entered.
- **Termux exits / SSH drops:** Android 12+ can stop background/phantom processes. See the [Termux Android 12+ notice](https://github.com/termux/termux-app#installation). Receiver arming is not an assurance that the SSH service is reachable.

API 31/36 emulator instrumentation and local API 35 loopback tests passed. External SSH through Termux on a physical phone is **not tested here**; these commands are setup instructions, not a claim of successful hardware acceptance. See [test evidence](TEST_REPORT.md).
