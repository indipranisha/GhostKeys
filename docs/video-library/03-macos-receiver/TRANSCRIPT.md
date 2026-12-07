# Set up the macOS Receiver

Remote Login, Accessibility and the correct focused app.

## 1. Enable Remote Login

- Open System Settings → General → Sharing.
- Enable Remote Login for your account.
- Use that account on the Sender.

Use the SSH port your Mac is actually listening on.

## 2. Grant Accessibility

- Open Privacy & Security → Accessibility.
- Allow the Receiver’s actual GUI runtime.
- Restart GhostKeys Receiver afterward.

The Python / GUI runtime may need the permission.

## 3. Focus a supported text field

- Keep the Mac unlocked.
- Focus a plain editor for the first test.
- Arm the Receiver for that target.

Secure login and firmware screens are unsupported.

## 4. Check the exact output

- Send repeated spaces and two lines.
- Compare source and received text.
- Review autocorrect if the text changes.

Host autocorrect and formatting can transform input.

**Allow access. Restart. Focus.** Keep the Receiver runtime path stable.
