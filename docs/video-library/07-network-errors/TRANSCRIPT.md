# Fix Network connection errors

Identify reachability, SSH and Receiver forwarding separately.

## 1. Timeout or No route to host

- Confirm the receiver’s current IP.
- Check that the local network is reachable.
- Review VPN, guest Wi-Fi and isolation.

Check local access without disabling all protection.

## 2. Connection refused

- Check the SSH service is running.
- Check the actual listening SSH port.
- Check the host’s specific firewall rule.

Common examples: desktop 22, Android built-in 8022.

## 3. SSH works, Receiver unavailable

- SSH Port and Receiver Port differ.
- Keep the Receiver app running.
- Check its loopback forwarding destination.

The Receiver Port commonly uses 8765.

## 4. Administratively prohibited

- Inspect the SSH forwarding policy.
- Allow only the needed loopback service.
- Keep SSH host-key verification enabled.

Do not enable unrestricted forwarding as a shortcut.

**Find the failing layer first.** A successful ping does not prove SSH is reachable.
