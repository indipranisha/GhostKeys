# GhostKeys over Cloudflare Tunnel
## Debian sender → Mac receiver

GhostKeys continues to use the Mac’s own SSH login. Cloudflare provides the private route between the two devices. The Mac runs **cloudflared**; Debian runs **Cloudflare One Client (WARP)**. This setup needs no VPS, public hostname, DNS changes at Host.co.in, or inbound port forwarding on your router. Don’t use a Quick Tunnel (trycloudflare.com) for this SSH setup.

**What was verified:** GhostKeys worked after Debian connected the Cloudflare client. An off-LAN test and a matching Cloudflare firewall log entry were not separately confirmed.

### Before you start

Write down the Mac’s **private IPv4 address**, its **SSH port** (usually 22), the **Mac login username**, and the **exact Zero Trust team name**. This guide uses `192.168.1.50` as an example; replace it with your Mac’s address everywhere. A DHCP reservation on your router can keep that address from changing. Keep the Mac awake and online while testing.

## 1. Enable SSH on the Mac

1. Open **System Settings → General → Sharing → Remote Login**.
2. Turn on Remote Login. Under **Allow access for**, select **Only these users** and add the account you’ll use from Debian. Leave full disk access off.
3. Use an SSH key if your GhostKeys sender configuration supports it. Before accepting a new SSH host key, compare its fingerprint with the matching host key on the Mac. For example, to display the Mac’s Ed25519 fingerprint, run this **on the Mac**:

   ```bash
   ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
   ```

   If the client presents a different key type, compare it with that type’s public host key instead. Don’t bypass verification.

[Apple Remote Login guide](https://support.apple.com/guide/mac-help/allow-a-remote-computer-to-access-your-mac-mchlp1066/mac)

## 2. Create the Cloudflare tunnel and private route

1. In [Cloudflare One](https://one.dash.cloudflare.com/), open the Zero Trust account you plan to use. Confirm its subscription is active.
2. Go to **Networking → Tunnels → Create a tunnel**. Name it something like `ghostkeys-mac`. Select **macOS** and run the dashboard’s install command **on the Mac**, then wait for the tunnel to show **Healthy**. Keep the tunnel token private.
3. Open **Networking → Routes → Add CIDR route**, or use the **Routes** tab on the tunnel. Add your Mac’s IPv4 address as a **/32**, for example `192.168.1.50/32`, and associate it with `ghostkeys-mac`. This routes one device, not your entire LAN. Do not create a public hostname.

[Cloudflare private SSH and IP routes](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/use-cases/ssh/ssh-device-client/)

## 3. Restrict access and set split routing

1. **Device enrollment:** Go to **Team & Resources → Devices → Device profiles → Management → Device enrollment permissions → Manage**. Create an **Allow** policy for your exact email and select an enabled login method, such as **One-time PIN**. Don’t leave a broad **Everyone** allow policy on a new personal setup. [Enrollment permissions](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/deployment/device-enrollment/)
2. **TCP proxy:** Under **Traffic controls → Traffic settings**, enable **Allow Secure Web Gateway to proxy traffic → TCP** before relying on the network rules.
3. **Network rules:** Under **Traffic controls → Firewall policies → Network**, add these rules in order. Make sure no broader rule above them matches this traffic first:

   | Order | Action | Match |
   | --- | --- | --- |
   | 1 | Allow | Destination IP = Mac IP; protocol = TCP; destination port = 22 (or your actual SSH port); user email = your enrollment email. Match all conditions. |
   | 2 | Block | Destination IP = Mac IP. This catches other traffic to the Mac through Gateway. |

   The email rule restricts identity, not one specific physical device. The Mac still requires its own SSH authentication. [Gateway network policies](https://developers.cloudflare.com/cloudflare-one/traffic-controls/network-policies/)
4. **Split tunnels:** In the device profile Debian will use, set service mode to **Traffic and DNS**. In the onboarding wizard, at **Set default routing**, select **Include mode**, then **Continue**. At **Manage split tunnels**, add the same Mac IP with `/32` and no port. Keep any Cloudflare entries required for enrollment and client operation. If you’re editing an existing profile, avoid changing a profile shared by unrelated devices. [Split Tunnels guide](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/configure/route-traffic/split-tunnels/)

The private route makes the Mac reachable; the split-tunnel entry sends Debian’s traffic there; the Gateway rules restrict which traffic is allowed. These are separate settings.

## 4. Enroll Debian, then verify SSH

1. Install the [Cloudflare One Client for Debian](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/deployment/manual-deployment/). Enroll it into your Zero Trust team, not consumer WARP. For package installation, use [Cloudflare’s Linux repository](https://pkg.cloudflareclient.com/).
2. Run this on Debian as your regular user, substituting the exact team slug. If the team domain shown by Cloudflare is `example-team.cloudflareaccess.com`, the slug is `example-team`.

   ```bash
   warp-cli registration new YOUR_TEAM
   ```

3. Use the browser window opened by the command. Sign in with the allowed email and choose **Open Link** if prompted to return to the client. Then run:

   ```bash
   warp-cli registration show
   warp-cli connect
   warp-cli status
   ```

4. For a meaningful tunnel test, put Debian on a different network, such as a phone hotspot, while the Mac stays at home. Confirm WARP is connected. Replace the username and address below; also change `22` if you configured another SSH port.

   ```bash
   ssh -p 22 MAC_USERNAME@192.168.1.50
   ```

   Verify the host key before accepting it. Once you see the Mac’s shell, type `exit`. With [Gateway Network logging](https://developers.cloudflare.com/cloudflare-one/traffic-controls/get-started/network/) enabled, confirm the connection matched your SSH allow rule. A successful login by itself doesn’t prove which rule was applied.

## 5. Test GhostKeys

1. Start GhostKeys Receiver on the Mac and grant its Accessibility permission if prompted. Keep its service private.
2. In GhostKeys Sender on Debian, enter the same Mac IPv4 address (**without /32**), SSH port, Mac username and SSH credentials. Enter the **GhostKeys Receiver port and token** in their own fields. The receiver port is not the SSH port and does not belong in the Cloudflare firewall allow rule.
3. Connect, arm the receiver, focus a blank TextEdit document, and send one short line. Stop or disarm when you finish. Don’t publish the raw GhostKeys receiver port.

[GhostKeys Linux Sender documentation](https://github.com/indipranisha/GhostKeys/tree/sender-linux#readme)

## Performance benchmark

**Acceptance requirement:** With Debian Sender connected to macOS Receiver through Cloudflare Tunnel, deliver a 100-word plain-text block in **20 seconds or less (at least 300 WPM)**. The received text must match the source exactly, with no missing, duplicate, or reordered characters.

1. Use the same non-sensitive 100-word fixture for every run. The original benchmark block was 464 characters, including spaces.
2. Set the sender to **800 WPM**, set **Pause interval** to `0`, and turn **Mistakes** off. Use a blank plain-text TextEdit document with automatic substitutions disabled.
3. For the tunnel run, put Debian on a separate network with WARP connected and confirm the SSH session traversed Cloudflare in Gateway Network logs. Time from the first visible character to the last, excluding the startup countdown. Compare the received text with the source.
4. Repeat on the same LAN with WARP off as a comparison. Record elapsed time, route, app versions, and whether the text matched. The tunnel run is the acceptance test.

**Reported baseline (before optimization):** 35.96 s on LAN and 76.07 s through Cloudflare for 100 words. The 20-second tunnel requirement has not yet been met in the reported test.

## Troubleshooting

| Symptom | Start here |
| --- | --- |
| Not sure of the team name | Use the exact Zero Trust organization name shown by Cloudflare. The display name and tunnel name aren’t reliable substitutes. If Custom pages doesn’t display it, Cloudflare documents that **Networking → Mesh → Add participant → Add device** can display the organization name if that workflow is available. Don’t enable Mesh or create a node just to read the name. [Cloudflare’s Add device flow](https://developers.cloudflare.com/mesh/get-started/#2-connect-a-client-device) |
| Enrollment browser opens a 404 | Don’t manually open the bare `/warp` URL; it lacks the active session. Check the exact team slug using the command below. HTTP 200 confirms the team domain is reachable, not that enrollment is allowed. If it returns 404, recheck the slug, selected Cloudflare account and subscription activation before retrying. If the domain check succeeds but enrollment still fails, check the permitted email and login method, then initiate a fresh browser session from `warp-cli`. Never share enrollment URLs, codes or tokens. |
| WARP says Connected, but SSH times out | Check that the tunnel is Healthy, the Mac is awake, its IP hasn’t changed, and the same /32 is in both private routes and Debian’s Include list. Check Gateway logs for a block. If the connector itself can’t come online behind an outbound firewall, see [Cloudflare Tunnel firewall requirements](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/tunnel-with-firewall/). |
| SSH says Connection refused or Permission denied | For refusal, check Remote Login and the SSH port. For permission denied, check the Mac username, allowed users and SSH key or credentials. Don’t broaden the Cloudflare rules to fix an SSH login error. |
| SSH works, but GhostKeys fails | Check the receiver is running and armed, the port and token match, and Accessibility is enabled. If the error mentions opening a forwarded channel, verify that the Mac’s SSH service permits the TCP forwarding GhostKeys uses. |

Team-domain check, run on Debian after replacing `YOUR_TEAM`:

```bash
curl -sS -o /dev/null -w 'HTTP %{http_code}\n' \
  'https://YOUR_TEAM.cloudflareaccess.com/cdn-cgi/access/certs'
```

To stop using the path from Debian, run `warp-cli disconnect`. For a dedicated test tunnel you no longer need, stop the dedicated connector on the Mac; don’t stop a connector that serves other apps.

### Local transport optimisation validation

See [PERFORMANCE_VALIDATION.md](PERFORMANCE_VALIDATION.md) for bounded receiver-paced batches, measured isolated results, safety limits and exact real-endpoint retest steps. The real Cloudflare acceptance benchmark is still unverified; simulated results are not a Cloudflare pass.
