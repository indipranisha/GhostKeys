# UI/UX update candidate — 9 December 2026

This document records local changes and validation. It is not a stable-release announcement. The published version remains unchanged while the remaining platform validation gates are open.

## Desktop Sender

Editing tools show both icons and labels: Cut, Copy, Paste, Select all, Undo, Redo and Clear. Icon-only editing tools are reserved for Android and iOS Senders.

- Settings put Receiver IP, SSH Port, Local Port and Receiver Port on one row, and SSH Username and Password on the next. Receiver Token has icon-only Paste and Clear actions. Paste replaces the draft token and trims surrounding clipboard whitespace. Cancel is an icon at the top right; Save shares the credential-store row. Cancel leaves stored settings and credentials unchanged.
- Character/Batch choices have rounded corners with keyboard/radio-button semantics. Humanise switches retain the existing variables, disabled states, pacing and batching rules.
- The playback explanation is a single line. The existing live Words, Characters, Spaces and Sentences counters are retained.
- Connection details support selection, Copy and Select All, with automatic height adjustment. A Copy icon copies the complete current status/error, including multiline messages.

## Shared presentation

- Desktop and Android use matching closed-circuit artwork for Network Connected. Existing disconnected artwork is retained. The iOS Sender and Receiver keyboard use drawn circuit states. State changes still come from the existing confirmed connection state.
- About identifies Sender or Receiver and retains existing repository, update, creator and LinkedIn links. Logo contrast/shadow has improved without changing the brand artwork. Existing mobile update checks remain intact.
- Desktop icon-only About buttons now use a separate green update indicator; hidden button text is no longer relied on. Confirmed availability survives an offline check.
- Mac tray menus explicitly offer Show Window. Dock reopening restores the existing window. A missing native menu/hidden status item triggers the existing Dock fallback. macOS splash windows use a transparent image label and explicitly clear native opaque backing and rectangular window shadow.
- Android and iOS diagnostics received selectable text/copy controls where applicable. Android Receiver renders status immediately on resume and keeps its existing polling interval.

## Verified results

| Target | Result | Scope |
| --- | --- | --- |
| Mac Sender | 111 tests; 2 platform-specific skips | Full local suite, including settings Cancel/Save behavior, clipboard, status copying, update badge, tray restore, splash lifetime, counts, Humanise and batch regression tests. |
| Mac Receiver | 107 tests; 5 platform-specific skips | Full local suite, including token controls, persistent arming, selectable details, tray restore and splash. |
| Linux/Windows Sender source | 41 targeted Tk tests per Sender source pass on macOS | These do not constitute native Linux/Windows certification. Focus-dependent tests run sequentially after concurrent runs competed for Mac focus. |
| Android Sender | Debug/release builds, lint, 18 unit tests pass | Release APK is unsigned. Preview package is signed with the development debug key. |
| Android Receiver | Debug/release builds, lint, 13 unit tests pass | One native UI test passes in an isolated preview package on the connected Samsung phone (API 37). |
| iOS Sender | Simulator build and 8 simulator tests pass | Includes persisted credentials and editor/clipboard behavior. |
| iOS Receiver | Simulator Release build and 7 relay/protocol tests pass | Includes embedded keyboard compilation. |
| All six desktop roles | Python syntax validation | Shared components synchronized; no protocol/transport changes. |

Android device-specific results and artifacts are recorded in the local artifact directory's validation report. Build/lint success does not imply every device interaction was tested.

## Remaining release gates

- The connected Samsung phone reports API 37. Three Android Sender Compose interaction tests fail in Espresso before app interaction because the test driver looks for the removed InputManager.getInstance method. One developer-link test passes. Do not bypass Android security protections to work around this. Run the interaction suite on API 31–36, or separately validate a supported test-driver update.
- Native Linux and Windows desktop UI/tray/splash behavior has not been exercised in this Mac-only session. Windows executable installers have not been rebuilt here.
- Revised iOS UI has simulator validation only. A paired iPhone is visible, but these changes have not been installed or tested on it. Prior physical-device results are not a substitute for validation of this UI candidate.
- No new real-network end-to-end typing benchmark or resource/battery profiling was performed for this presentation-only change. Existing transport logic is unchanged; automated pacing, stop and ambiguous-acknowledgement checks are retained.
- Visual review on actual desktops, font scales and the supported Android API matrix is still required before stable publication. Automated geometry and interaction checks are evidence only for their stated environments.

## Safety and installation

Live installations and their credentials were not replaced. Temporary Android preview packages use separate package IDs and data stores; they are removed after testing. APK release outputs are unsigned and cannot be installed directly. iOS simulator archives cannot be installed on an iPhone. Preview builds are for local review, not automatic updates.

No version bump, tag, remote push or release publication is included in this UI candidate. User-owned social-preview artwork and iOS development-team settings are preserved.


## Mac Sender refinements — installed test candidate

- Main logo: initially 40 to 50 logical pixels (+25%), then 50 to 65 logical pixels (+30%) after the latest review. Minimum width: 900 to 936 pixels (+4%); all seven labeled editing tools must remain visible at that width.
- Settings/About close glyphs: 24 to 14 pixels (40% reduction rounded). Settings Paste/Clear/Save glyphs: 24 to 17 pixels (30% reduction rounded).
- Settings/About icon button backgrounds: approximately half the prior area, with icon sizes unchanged. Area reduction is applied through compact padding, rather than shrinking the glyph a second time.
- Escape cancels Settings without saving and dismisses About. Opening About now moves focus to its window so Escape works immediately.
- Manual Disconnect now clears the stale Connected status text. Failure-specific disconnect messages remain intact.

These refinements are local to the Mac Sender. No release or version change is included.


The installed-module regression suite ran 110 tests with 2 platform-specific skips. It exercises Cut/Copy/Paste/Select all/Undo/Redo/Clear, settings cancellation and validation, token controls, About reuse, update indicators, selectable diagnostics, repeated native menu hide/restore, Dock reopen and splash lifecycle. The installed Python modules are preloaded from `~/.local/share/ghostkeys-sender` before loading repository tests, preventing an accidental source-only test.

A redundant deferred window-raise callback produced a Tcl error after a window had closed; it was removed and the installed suite rerun. Saved settings were compared with their pre-test snapshot and remained unchanged. No protocol or credential-store behavior was modified.


Latest Mac-only review: the startup logo now uses an AppKit borderless, non-opaque NSPanel with a clear background and no shadow instead of a Tk transparency surface. The status/error Copy glyph is 14 px with a smaller background. Unchanged toolbar/playback button states and unchanged status wrapping are no longer reapplied on every poll/configure event, reducing needless redraw work. About is constructed while hidden and then presented. The native red/yellow/green title-bar controls remain macOS Close/Minimize/Zoom controls; the in-app cross is separate.


### 10 December 2026 follow-up

The native About construction benchmark (isolated Mac Sender with tray enabled) measured 75.93, 58.04 and 58.72 ms across three openings. This measures native dialog construction/presentation and is not a claim of end-to-end pointer latency. The splash is now an AppKit NSPanel with a clear window background, non-opaque window and image view, no native shadow, and a two-second zoom/fade lifetime. The main logo is 65 px; the status-message Copy icon is 14 px and its background area is approximately 40% smaller. Native macOS dialog title bars retain Close/Minimize/Zoom controls.


### Native dialog controls removed — 10 December 2026

Settings and About now hide the macOS Close, Minimize and Zoom buttons. Their title bars remain available for moving the windows. The in-app cross and Escape dismiss the dialogs; Settings draft edits are discarded without saving. The main application window keeps its normal macOS controls. Native AppKit assertions verify all three dialog buttons are hidden, and regression tests cover both the cross and Escape cancellation paths.
