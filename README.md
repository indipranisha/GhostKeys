<p align="center"><img src="ghostkeys-logo.svg" width="96" height="96" alt="GhostKeys logo"></p>

# GhostKeys — Debian/Ubuntu Linux Receiver

Version **1.2.2** · Private repository · Release `v1.2.2` · Role branch `receiver-linux`

This branch contains the Debian/Ubuntu Linux receiver only. Install a counterpart on the other computer: [sender-linux](https://github.com/indipranisha/GhostKeys/tree/sender-linux) · [sender-windows](https://github.com/indipranisha/GhostKeys/tree/sender-windows).

## Install and launch

Follow [INSTALLATION.md](INSTALLATION.md). Installation is a single installer command after the private checkout is authenticated. Then **double-click GhostKeys Receiver** on your Desktop; no terminal is needed for everyday use. It also appears in the application menu.

## Daily use

1. Launch the receiver on its desktop; share its token privately.
2. Open sender **Settings**, save receiver IP, SSH username/credentials, token and port values, then **Connect**. Verify the SSH fingerprint on first connection.
3. Click **Arm** on the connected sender or **Arm receiver** locally. Arming is never automatic on connection.
4. Paste text, choose timing, focus the receiver destination and **Start / Resume**. **Pause** retains the next character and remaining delay. **Stop** ends playback and keeps the receiver armed.
5. **Disarm** on either endpoint explicitly disables input. Sender Disarm also stops playback. Completion, focus changes, Escape, disconnect and expired heartbeats do not disarm the receiver. Each new receiver launch starts disarmed.
6. Sender **Quit** disconnects and closes the sender. Receiver window close minimizes it; use **Quit receiver** or its tray menu to exit.

## Controls and settings

- Green/red SSH tags show authenticated application connectivity; green Armed, red Disarmed and grey Unavailable receiver tags show input readiness. State revisions prevent delayed heartbeats from reversing newer arm/disarm acknowledgements.
- IP-only summaries show Sender IP, Receiver IP, Local Port, Receiver Port and SSH Port. Sender connections always use IPv4; saved hostnames resolve to an IPv4 address.
- Speed: 1–400 WPM, five characters per word. Pause bounds/countdown: whole milliseconds. Fixed every-N or random character intervals; optional ASCII-letter mistakes are corrected with real Backspace events. Actual speed depends on network and OS input latency.
- Clipboard toolbar, right-click menus and keyboard shortcuts work in text/settings fields. The editor is locked against changes during playback; copying remains available.
- Passwords/tokens use the OS credential store when remembered. Other settings use the per-user configuration folder; no text payload or token is logged.
- Receiver Settings changes its loopback listening port immediately while disconnected and manually disarmed. Occupied/invalid ports preserve the old listener. SSH Port records the OS SSH service port; it does not configure sshd. Match the receiver and sender settings.
- **About → Check for updates** fast-forwards only this role's original Git checkout, preserves credentials/settings, installs Python requirements and refreshes launchers. Quit/reopen afterward. Keep the source checkout at its recorded path, on this branch and free of local edits/commits. OS packages/permissions remain installer tasks.

## Icons and licensing

The selected Microsoft Fluent Color set is bundled offline. Some action glyphs use recolored Microsoft Fluent filled variants where no color variant exists. Images retain text labels. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [ICON_SOURCES.json](ICON_SOURCES.json) for the MIT license, exact sources and pinned upstream revision.

## Verification and releases

See [TEST_REPORT.md](TEST_REPORT.md), [CHANGELOG.md](CHANGELOG.md) and the **Desktop verification** GitHub Actions run for this branch. Stable release `v1.2.2` is published only after the checks pass. Its tag identifies the sender-linux commit; downloadable source archives and verification.json pin the exact tested commit/tree for each of the five role branches.

The tested scope is documented explicitly. Task-based developer usability review is not a human usability study or an unlimited-duration soak test.

This software injects OS keyboard events over an authenticated, encrypted SSH tunnel; it is not a physical USB HID peripheral. Connector shape (USB-B/USB-C) does not establish USB device-mode support. It cannot operate in firmware/UEFI or secure login desktops.

Developer: **Progressive Prateek (@indipranisha)**. Repository: [GhostKeys](https://github.com/indipranisha/GhostKeys).

Platform requirements: X11 desktop with xdotool/python-xlib; Wayland is unsupported.

## GhostKeys 0.16.0 desktop changes

Quit sender/receiver is immediately to the right of About. Sender Minimize to tray is at the bottom right. Use **Show GhostKeys Sender/Receiver** in the tray/menu-bar menu to restore a hidden window, or open its Desktop/Application shortcut again: the existing instance is restored through authenticated local IPC. If a restorable tray is unavailable, minimize uses the taskbar/Dock rather than hiding the window.

During playback the current character is highlighted amber while in flight and teal after acknowledgement; previously acknowledged text stays pale green and the editor scrolls to follow it. Pausing retains that position. Highlights track the submitted text, including spaces, line breaks and Unicode; temporary typo/backspace events are represented by their intended character. Input errors do not mark uncertain characters as acknowledged.

Renaming preserves saved credentials/settings in the legacy `ssh-hid-keyboard` configuration directory. After updating, fully Quit the previous application, then reopen **GhostKeys** from the new Desktop/Application shortcut. See BRAND.md for the logo canvas and exact tagline.

## 1.2.2 status and tray behavior

Application health is checked every **1 second**, independently of whether the OS SSH service is running. The sender clears stale connection/remote arming within **4 seconds** of its last acknowledgement; the receiver releases a silent sender within **5 seconds**. Graceful Quit/disconnect normally clears the peer sooner. The receiver's local arming remains enabled until manual Disarm or Quit; **Receiver: Armed** explicitly distinguishes readiness from an active connection. After receiver Quit, the sender shows **Receiver: Unavailable**.

Left-click the Linux Xorg/Windows tray icon to restore. Right-click for **Show GhostKeys**, **Minimize to tray** and **Quit** (receiver also has Disarm). On macOS, click the menu-bar icon for these actions. Xorg uses an application popup because pystray has no native Xorg menus. If the tray host is unavailable, minimization uses the taskbar/Dock and reports that fallback; reopening the Desktop shortcut always provides another restore route.

About now contains the app logo, developer, exact tagline and compact update/repository actions. Icon licensing is kept in THIRD_PARTY_NOTICES.md. This is a **beta prerelease**, not the final 1.0.0 release. Upgrade both endpoints and fully Quit/reopen old tray instances after updating.

## Beta.1 fixes

About is a single window per application: repeated clicks restore/focus it, and closing it allows it to be opened again. Update still closes About before starting the update.

The sender displays a live **Words / Characters** count below its textbox. Words are whitespace-separated groups; characters include spaces and line breaks, exclude Tk's implicit final newline, and count Unicode code points. Counts follow typing, pasted text, cut, undo and clear.

For **Random pause interval (1–N chars)**, N is the maximum gap: each next pause is scheduled after a random 1 through N intended characters, with a duration inside the configured millisecond range. Fixed mode still pauses every N characters. Interval 0 disables pauses; the live timing summary also identifies a zero duration. Pauses happen between complete corrected-character operations, never between a wrong letter and its Backspace correction. Mistake decisions and pause scheduling use independent randomness. The sender shows a millisecond pause countdown; Pause/Resume preserves the remaining wait. No extra pause occurs after the final character.

## 1.2.2 controls and transfer totals

On the receiver, hover the icon buttons for **Copy token** or **Refresh token**. Refresh saves a new token and disconnects the current sender; old tokens immediately stop authenticating. Share the new token privately, update sender Settings and reconnect explicitly. Receiver **Disconnect** also ends input/ownership but preserves manual arming. The receiver never initiates a connection. Minimize to tray is at the bottom right.

Status appears only in the top connection row: green **SSH: Connected / Receiver: Armed**, red **SSH: Disconnected / Receiver: Disarmed**, or grey **Receiver: Unavailable** when the sender cannot verify the receiver. A receiver left running can remain Armed while SSH is Disconnected. Every application button has a tooltip and readable disabled/pressed colors. IP/port details below contain no duplicate connection-state text.

Both endpoints show transferred **words, characters, UTF-8 bytes and bytes/second** with the connection details. These are receiver-applied intended characters: a corrected letter counts once, spaces/Returns count as characters, and temporary mistake/Backspace keystrokes are excluded. Words are separated by whitespace, including across multiple sends in the same connection. Last totals remain after disconnect, reset on a new sender connection or app restart, and are not stored to disk. The sender requires the 1.1 receiver's transfer-statistics capability; upgrade both endpoints.

The private repository is now **indipranisha/GhostKeys**, with the same five role branches and GhostKeys logo in the README. Original official URLs redirect on GitHub; the new updater accepts and migrates old official origins while preserving config/credential directories. Existing in-app updates can fetch through the redirect; fully Quit/reopen afterward. For a manual checkout update, use `git remote set-url origin https://github.com/indipranisha/GhostKeys.git`, `git pull --ff-only`, then rerun this branch's installer. See UI_DESIGN.md for the status design canvas.

## Simple OS tooltips

Tooltips use native **AppKit** help on macOS and standard **Windows tooltip controls** on Windows, so the OS supplies their font, colors, positioning and hover behavior. Linux uses a small plain Tk/X-resource box with TkTooltipFont and a thin border. If native integration is unavailable, the same plain fallback uses semantic system colors on macOS/Windows. There is no custom navy tooltip card, icon or balloon. Help appears on mouse hover; keyboard focus alone does not open a popup.

After About → Check for updates, fully Quit the app (including the tray) and reopen it to load the new tooltip implementation. Existing settings and tokens are retained.

## 1.2.2 preferences and connection recovery

Sender **Timing** contains speed and start countdown. **Humanise** groups the character pause interval, minimum/maximum pause in whole milliseconds, random 1–N-character intervals, and **Introduce typing mistakes** with its letter rate. Random pauses and corrected mistakes can be enabled together. Corrected mistakes use Backspace and preserve the intended text.

Sender **Settings** contains Receiver IP / SSH Port, SSH username, password/passphrase, optional private key, Receiver token, then Local Port / Receiver Port. Connections always use IPv4. IP version and Sender IP controls are removed; sender IP in connection details is measured automatically. Save validates ports and the IPv4 destination. Cancel or Escape discards edits. Passwords and tokens retain OS credential-store protection.

If an SSH channel cannot open, the sender now reports the failure without a socketserver traceback. Check that the receiver application is running, that **Receiver Port** matches in both apps, and that the receiver's SSH service permits TCP forwarding. A network drop, timeout or server refusal can cause this error; the message alone does not identify which. The sender clears peer status through its fixed health checks and stops playback. Reconnect explicitly, inspect the destination before restarting, and do not assume an unacknowledged character was absent: uncertain input is never replayed automatically.

Header and About marks in both apps have a soft 10% opacity background shadow. Update both endpoints from **About → Check for updates**, fully Quit old tray/app instances and reopen the shortcuts. About should show **1.2.2**. The five role branches, private visibility, receiver arming behavior and stored credentials remain unchanged.

## 1.2.2 compact sender preferences

Timing and Humanise use compact rounded tabs in the GhostKeys teal/slate palette, with visible keyboard focus and standard tab navigation. Their values remain intact when switching pages. The explanatory mistake paragraph is removed; **Introduce typing mistakes** and its rate remain functional alongside fixed/random character pauses.

Receiver token is immediately above the paired Local Port / Receiver Port row in sender Settings. IPv4 is the fixed connection family; there is no IP-version selector or Sender IP setting. Legacy IP-family and saved sender-address preferences are ignored on load and omitted from new config saves. Other saved settings and OS-stored credentials remain. If an existing Receiver IP is IPv6, replace it with that machine's IPv4 address before connecting.

## Stable release 1.2.2

This refines stable 1.2.1 with 6px Timing/Humanise tab corners and 4px action-button corners. Existing typing, connection, clipboard, tooltip and keyboard behavior is retained. Use **About → Check for updates**, fully Quit old app/tray instances, and reopen the shortcuts. About should show **1.2.2**. The repository remains private and the five role branches keep their existing names.

## Corner styling in 1.2.2

Timing/Humanise tabs use a fixed **6px** corner radius. Action buttons throughout the sender and receiver use a fixed **4px** radius, including toolbar, connection, token-icon, Settings, About, Quit and tray-minimize buttons. Existing colors, icons, labels, keyboard focus, disabled states and actions are retained.
