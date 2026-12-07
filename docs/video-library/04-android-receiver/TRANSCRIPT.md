# Set up the Android Receiver

Use the built-in SSH service and the GhostKeys keyboard.

## 1. Install the regular Receiver

- Use the signed GhostKeys Receiver APK.
- Android 12 or newer is required.
- Its SSH service is built in.

An in-place official update preserves app settings.

## 2. Create the app’s SSH account

- Choose an app-specific username.
- Set a password of 12–256 characters.
- Save the SSH port, normally 8022.

This is the app’s account, not a Termux account.

## 3. Start SSH and allow access

- Start the Built-in SSH oval.
- Allow Local Network if requested.
- Allow notifications if requested.

Keep the Sender on a reachable trusted network.

## 4. Enable and select the keyboard

- Enable GhostKeys Receiver as a keyboard.
- Select it in the target text field.
- Connect, arm, then test plain text.

Read Android’s input-method permission notice.

**Built-in SSH. Selected keyboard.** The regular Receiver needs no Termux.
