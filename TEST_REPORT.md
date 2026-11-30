# GhostKeys 1.1.0-beta verification

A beta prerelease is published only after each exact role commit passes its native-OS Desktop verification workflow. Release notes and verification.json link those immutable runs. This beta is not a final stable 1.1.0 release.

## Acceptance coverage

- Receiver token rotation persists atomically, revokes old authentication under the same gate lock as input, disconnects the current sender and preserves manual arming. Failed writes preserve the previous token/connection. A real button/protocol test verifies Copy/Refresh icons, new-token persistence and rejected old-token requests.
- Receiver Disconnect ends ownership and typing; late heartbeats/keys are rejected, arming and last totals remain, and a new explicit connection starts fresh totals.
- Receiver-applied intended text counts words, Unicode characters and UTF-8 bytes. Corrections count once, excluding temporary wrong letters/Backspace. Counts stream across sends without storing text. Both endpoints render totals/rate with IP/port details. Sender rejects stale peer/older totals.
- Exact green/red/grey labels: SSH: Connected, SSH: Disconnected, Receiver: Armed, Receiver: Disarmed, Receiver: Unavailable. State tags are grouped at the left of the top connection row; connection details do not repeat connected/disconnected text.
- Every application Button, including compact About actions and icon buttons, has a hover/focus tooltip. Tests exercise tooltip show/destroy cleanup and check at least 4.5:1 text contrast for normal, active, pressed and disabled button styles.
- Receiver controls use a compact layout with content-sized details, icon-only Copy/Refresh, bottom-right Minimize to tray, and legible disabled primary controls. Native GUI tests check control placement, unclipped buttons and section height.
- All preceding regressions remain: exact Space/Return, pause/resume, independent random pauses/corrections, live counts/highlights, heartbeat expiry, manual-only arming, native tray restore, single-instance lifecycle, configurable ports, credential preservation and updater rollback.
- Official old repository URLs remain accepted for upgrades and migrate to indipranisha/GhostKeys; untrusted origins and dirty/wrong-role checkouts remain rejected. Branch names and legacy per-user credential/configuration identifiers remain unchanged.

## Design and developer usability review

The requested AI Graphic Design/Superdesign workflow produced a single 1200×800 status specimen in the existing GhostKeys brand canvas, using the original logo. Exact version/action copy was corrected in an editable revision. UI_DESIGN.md records the palette, placement and canvas link. Automated native GUI walkthroughs cover tags, contrast, icon tooltips, disconnect/refresh, statistics and compact placement. Direct on-screen visual review requires an unlocked desktop; it is separate from the recorded automated checks. This is not a participant-based usability study.

## Scope and limits

Native Windows tray-panel interaction and particular Linux panel policies still require destination acceptance; the automated Linux tray uses an XEmbed fixture with native XTest input. macOS input needs Accessibility; Linux receiver needs X11; Windows receiver needs an interactive desktop. Tests are bounded regression checks rather than an unlimited soak or all-hardware matrix. No physical USB HID or firmware/UEFI input is claimed. Transfer metrics reset on a new authenticated sender connection and app restart, remain visible after disconnect, and are not saved to disk. Successful receiver application of text may precede receipt of its network acknowledgement; uncertain keys are never automatically replayed.
