# GhostKeys 1.2.2 stable verification

Stable 1.2.2 is published only after each exact role commit passes its native-OS Desktop verification workflow. Release notes and verification.json link those immutable runs. It refines the reviewed stable 1.2.1 interface with smaller tab/button corners; input, protocol and control behavior remain unchanged.

## Acceptance coverage

- Receiver token rotation persists atomically, revokes old authentication under the same gate lock as input, disconnects the current sender and preserves manual arming. Failed writes preserve the previous token/connection. A real button/protocol test verifies Copy/Refresh icons, new-token persistence and rejected old-token requests.
- Receiver Disconnect ends ownership and typing; late heartbeats/keys are rejected, arming and last totals remain, and a new explicit connection starts fresh totals.
- Receiver-applied intended text counts words, Unicode characters and UTF-8 bytes. Corrections count once, excluding temporary wrong letters/Backspace. Counts stream across sends without storing text. Both endpoints render totals/rate with IP/port details. Sender rejects stale peer/older totals.
- Exact green/red/grey labels: SSH: Connected, SSH: Disconnected, Receiver: Armed, Receiver: Disarmed, Receiver: Unavailable. State tags are grouped at the left of the top connection row; connection details do not repeat connected/disconnected text.
- Every application Button, including compact About actions and icon buttons, has a hover tooltip. Tests exercise tooltip show/destroy cleanup and check at least 4.5:1 text contrast for normal, active, pressed and disabled button styles.
- Receiver controls use a compact layout with content-sized details, icon-only Copy/Refresh, bottom-right Minimize to tray, and legible disabled primary controls. Native GUI tests check control placement, unclipped buttons and section height.
- All preceding regressions remain: exact Space/Return, pause/resume, independent random pauses/corrections, live counts/highlights, heartbeat expiry, manual-only arming, native tray restore, single-instance lifecycle, configurable ports, credential preservation and updater rollback.
- Official old repository URLs remain accepted for upgrades and migrate to indipranisha/GhostKeys; untrusted origins and dirty/wrong-role checkouts remain rejected. Branch names and legacy per-user credential/configuration identifiers remain unchanged.

## Design and developer usability review

The requested AI Graphic Design/Superdesign workflow produced a single 1200×800 status specimen in the existing GhostKeys brand canvas, using the original logo. Exact version/action copy was corrected in an editable revision. UI_DESIGN.md records the palette, placement and canvas link. Automated native GUI walkthroughs cover tags, contrast, icon tooltips, disconnect/refresh, statistics and compact placement. Direct on-screen visual review requires an unlocked desktop; it is separate from the recorded automated checks. This is not a participant-based usability study.

## Scope and limits

Native Windows tray-panel interaction and particular Linux panel policies still require destination acceptance; the automated Linux tray uses an XEmbed fixture with native XTest input. macOS input needs Accessibility; Linux receiver needs X11; Windows receiver needs an interactive desktop. Tests are bounded regression checks rather than an unlimited soak or all-hardware matrix. No physical USB HID or firmware/UEFI input is claimed. Transfer metrics reset on a new authenticated sender connection and app restart, remain visible after disconnect, and are not saved to disk. Successful receiver application of text may precede receipt of its network acknowledgement; uncertain keys are never automatically replayed.

## Completed on-screen review — 2026-11-30

Direct Computer Use review of both 1.1.0-beta UI variants on the development Mac is complete. Isolated fixtures used the released Python runtime, temporary tokens and example peer addresses. The receiver's compact details, icon actions and bottom-right Minimize placement were inspected. Armed/disarmed and connected/disconnected tags, readable disabled Arm/Connect buttons, and the sender's grey Receiver: Unavailable state were confirmed on screen. Keyboard navigation reached the token icons and connection controls. Sender totals of 6 words / 46 characters matched 46 received UTF-8 bytes; disconnect retained these totals and cleared peer status. A receiver sample showed 3 words / 28 characters / 28 bytes. Temporary token-refresh feedback and persistent arming were also observed.

No runtime defects were found in this review. Tooltip creation/text/disposal and native keyboard injection retain the automated tests recorded above. Fixtures used the local authenticated application protocol with a simulated keyboard backend; this additional visual check does not replace native platform input tests or destination-machine acceptance. The user's live receiver token was unchanged. Release asset visual-review.json records this completion and supersedes the original pending visual-review note; published release tags and source archives remain unchanged.

## 1.1.0-beta.1 tooltip checks

Native tests verify AppKit tooltip registration/owner lifetime and updated button rectangles after resizing, plus Windows tooltip creation, pointer-sized TOOLINFO layout and one registered control. Native help uses OS drawing and hover timing; no Tk tooltip toplevel is created on the native path. Fallback tests verify a thin, plain system-font box, no navy background, no keyboard-focus popup, and cleanup of windows/timers/widget references. These checks run alongside the existing UI, lifecycle, typing and update regressions on each role's native CI platform. Linux uses Tk/X resource styling rather than claiming a native GTK control.

## 1.2.0-beta channel recovery and preferences

Sender transport tests establish an authenticated localhost SSH tunnel and exercise HTTP requests through it. They reproduce `SSHException: Unable to open channel.` after a successful connection, close a live transport, verify no exception reaches socketserver's request-thread handler, preserve a receiver-port/forwarding diagnostic, and prevent requests from replaying on the failed tunnel. An initial-probe failure closes the SSH client without binding a listener. Existing heartbeat tests check cleared SSH/receiver tags and stopped playback after loss; exact-key/no-retry tests remain in place.

Native Tk tests cover Humanise tab contents and combined pause/mistake settings; paired Settings rows; IPv4/IPv6 switching and persistence; invalid-port validation; Cancel preserving configuration/password/token; reuse of one Settings window; cleanup of switch images; and controls fitting the minimum main-window size. Existing branding/About tests cover logo dimensions and destruction. Existing receiver, tray, input and update suites run on the unchanged role-native CI matrix.

On-screen developer review on the Mac used an isolated sender fixture with example credentials and addresses. Humanise, paired Settings rows, the switch, Cancel/Save and the subtle header logo shadow were visible and legible. Cancel returned to the editor without changes. This visual check supplements automated native Linux/Windows GUI tests; it does not claim a physical test on the user's Debian laptop or a participant usability study. All release evidence is pinned in the release's verification.json after exact role commits pass CI.

## 1.2.1-beta simplified Settings and rounded tabs

The current sender tests supersede the 1.2.0-beta IP-switch checks. They verify that legacy IP-family/sender-address settings are ignored and no longer saved, connection resolution explicitly uses IPv4 even with a legacy IPv6 preference, IPv6 Settings input is rejected, Receiver token precedes both port fields, removed controls are absent, and Cancel preserves the original configuration and credentials. Repeated Settings open/close tests remain active.

Native Tk tab tests exercise Right/Left keyboard navigation and retained WPM/pause values, consistent selected/unselected padding, minimum-window control bounds, and image cleanup on destruction. Existing combined random-pause/mistake, exact-input/no-retry, SSH failure, heartbeat, tray, updater, token and receiver/input suites remain. Rounded tabs retain ttk focus and traversal rather than replacing the notebook with a mouse-only control.

On-screen Mac developer review used an isolated sender fixture. It confirmed the shortened Settings layout, token-above-ports order, absent IP controls, readable rounded tabs, and removed explanatory paragraph. Escape returned from Settings without saving. Selected/unselected tab spacing was corrected during review. This supplements native platform regression tests; it is not a participant usability study, an unlimited soak test or a physical test of the user's Debian laptop. Exact five-role CI results are linked from the release verification.json.

## Stable 1.2.1 acceptance

The same reviewed interface and regression suites apply to the stable promotion. All five exact stable role commits must pass their native Linux, Windows or macOS workflow before publication. The release records commit and source-tree hashes for each role archive. Stable status does not expand the documented input, tray, permission or hardware-support matrix. The preceding beta visual/usability observations remain applicable to this unchanged interface.

Stable-promotion validation exposed a Windows launcher-fixture cleanup race: the shortcut target wrote its marker before pythonw had exited, leaving its working directory briefly locked. The test now waits for the launched process to finish before removing the fixture, with a bounded launch timeout. This changes test synchronization only; product shortcut/runtime behavior is unchanged.

## 1.2.2 corner refinement

Existing GUI checks continue to cover compact About actions, button text contrast in all states, icon/tooltips, receiver control placement, keyboard tab navigation, clipboard actions and minimum-window layout. Branding/image lifecycle checks now include the shared rounded-button backgrounds. On-screen developer review checks 6px tabs and 4px default/primary/danger/compact/icon button backgrounds against both card and header surfaces. Each exact released role commit must pass the existing native platform workflow; release notes pin those results.


## 1.3.0 acceptance

New checks verify stable-version discovery against an isolated private-origin Git fixture without source/install mutation, rejection of incompatible metadata, and native borderless splash lifetime/main-window restoration. Existing clipboard, status, tray, protocol, input, timing, connection, settings, updater and platform suites remain required. Five-role native CI results are recorded in release evidence after completion; no unperformed hardware or participant testing is claimed.
