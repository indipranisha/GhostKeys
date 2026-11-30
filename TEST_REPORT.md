# GhostKeys 1.0.0-beta.1 verification

This is the requested beta prerelease. Each role tag is published after its exact commit passes native-OS CI. Release notes link the immutable test runs and include verification.json. Previous stable releases remain available.

## Functional and stability coverage

- Application heartbeats every 1 second, a 4-second sender freshness watchdog and a 5-second receiver lease. Receiver Quit rejects late requests and clears arming/ownership. Sender Quit disconnects explicitly; abrupt sender loss clears ownership on expiry. Delayed responses from previous connections cannot restore stale UI state.
- Connection and arming have separate meanings: a receiver left open remains locally armed until Disarm or Quit, with an explicit no-sender label while disconnected. The sender never retains a remote armed state after connection loss.
- Tray left-click restore, right-click menu (including a Tk bridge for Xorg), Show/Minimize/Quit actions, native Mac menu and window-host-loss fallback. Native Linux tests use a synthetic XEmbed host and real X11 ButtonPress events; this is not a full physical-desktop panel compatibility test.
- Xorg icon rendering uses current Pillow resampling APIs. Unsupported tray hosts retain a taskbar/Dock route; shortcut relaunch also restores the existing instance.
- About logo, exact tagline, compact text-only update/repository buttons and removed credits in the dialog. Licensing remains in THIRD_PARTY_NOTICES.md. Header logo increases from 32 to 40 pixels (+25%); title changes from 18 to 13 points (nearest whole-point 30% reduction).
- Existing exact Space/Return, corrected mistakes/Backspace, Unicode progress, pause/resume, manual-only arming, port rebind/rollback, credential preservation, clipboard, update rollback and single-instance lifecycle regression tests remain in place. Repeated-session coverage is bounded, not an unlimited soak test.
- macOS bundles use numeric 1.0.0 display metadata and 1.0.0b2 build metadata; in-app/version/tag identity is 1.0.0-beta.1.

## UI/UX and usability acceptance

Developer walkthroughs inspect sender/receiver windows and About, verify compact actions and logo proportions, exercise menu restore/minimize repeatedly, check disconnected labels, and inspect live highlighting. Native-OS CI covers automated desktop controls and launcher behavior. This is a developer task walkthrough, not an external participant study.

## Limits

Native Windows tray panel interaction and Linux desktop policies require destination acceptance. The XEmbed fixture verifies application event handling rather than a specific user's panel. Mac receivers require Accessibility; Linux receivers require X11; Windows receivers require an interactive desktop. Target-editor autocorrect, keyboard layout and physical hardware are not universally tested. No USB gadget/firmware HID capability is claimed.

## Beta.1 regression additions

- A burst of 25 About invocations must leave one dialog; hidden dialogs restore and destroyed dialogs reopen correctly. Update closes and releases the dialog.
- Sender counts verify repeated spaces, blank lines, emoji, direct insertion, paste/replace, undo and clear. The implicit Tk terminal newline is excluded.
- The real transmit path verifies randomized pause positions/durations match with mistakes off versus 100% corrections for a fixed test seed. Gaps are bounded by N, durations remain within limits, and intended destination text is unchanged.
- Fixed frequency and disabled pauses remain covered. A real cooperative pause/resume test during a randomized wait verifies the corrected character is not replayed and the remaining delay is preserved.
- Native role CI and developer rendered-window review cover the updated UI. Randomized pause positions use deterministic test inputs for repeatability; production uses fresh independent randomness. Destination keyboard/tray limitations from the preceding beta still apply.
