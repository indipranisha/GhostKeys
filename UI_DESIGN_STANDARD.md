# GhostKeys UI/UX standard

Use the existing GhostKeys mark with a 10% shadow, role/version subtitle, compact cards and native platform controls. Brand teal is #1A9E8F; darker action teal #087E74 supports readable small white labels. Light backgrounds use #F0F4F3 / #F0F5F5, white cards, navy text and muted secondary labels. Existing iOS dark appearance uses semantic system colors.

- Header: GhostKeys mark/name; Settings gear (silver/grey), About information (violet, confirmed update dot), and red Quit/End-session where permitted. iOS uses the app switcher instead of force-exiting. Receiver companion controls never imply live keyboard arming across a process boundary.
- Status: equal-width Network and Receiver ovals, green after confirmed success, red disconnected/disarmed, grey unavailable. Pending actions stay non-successful until acknowledged. Disabled controls retain readable text.
- Sender: seven icon editing actions with accessible labels/tooltips; dynamic words, Unicode code points, spaces and punctuation-ended sentence counts. Timing contains WPM/countdown; Humanise contains pause/mistake options; Batch contains Character/Batch and 2–64 size. Humanise is read-only while Batch is selected.
- Desktop preference tabs retain 6px corners and action buttons 4px; status ovals retain 20px ends. Android/iOS adapt these tokens to dp/points and native controls. Card padding is 14dp/points on mobile; gaps 10. Keyboard keys use native constraints.
- Settings: labelled fields, token above ports, Cancel without applying changes, explicit Save; secret controls are masked. QR import does not save until Save. Camera-less devices use manual entry.
- About: logo, dynamic version, exact tagline “GhostKeys - Sent text remotely. Effortlessly!”, “Created with ❤️ by Prateek Dubey” with hyperlink, LinkedIn, compact Repository/Update actions and a red close cross. No icon-license wall or rollback dropdown in the main About view; license attribution stays in repository notices.
- Input safety: do not change focus guards, auth, credential storage, no-replay rules, explicit permission flows or process lifetime behavior for visual parity. Preserve platform-native accessibility, font scaling, keyboard handling and touch targets.

[Feature availability and intentional platform differences](FEATURE_MATRIX.md).
