# GhostKeys status design

AI Graphic Design/Superdesign canvas: https://superdesign.dev/teams/1b3e3ec2-3273-41d6-8bea-3557b493c8f9/projects/c97dd16d-e0a6-4c80-ae53-986f1284008d

Status board: bf1869ec-1c2e-43e4-9040-84ce46bb530b, editable board, 1200×800. The original GhostKeys logo is reused exactly; no new logo was generated. The board supplies color/spacing/type inference for the Tk widgets; editable status text remains native in the application.

| State | Foreground | Background |
|---|---|---|
| SSH: Connected / Receiver: Armed | #11633f | #e4f4e9 |
| SSH: Disconnected / Receiver: Disarmed | #9d2434 | #fdecef |
| Receiver: Unavailable | #52616b | #e9eef1 |
| Disabled button | #52616b | #e2e8ec |

Two top-row tags sit to the left of connection actions in both roles. Plain text labels supplement color. IP/port information and transfer statistics use a compact details area below; connection-state text is not repeated there. Icon-only token buttons retain tooltips; other buttons retain text plus hover names.

GitHub repository-header imagery is the owner's avatar rather than a per-repository logo. The correct app logo is displayed in the README; the private repository currently exposes no social-preview upload setting. Visibility remains private.

## Tooltip revision (1.1.0-beta.1)

Tooltip appearance delegates to AppKit on macOS and the standard common-control tooltip on Windows. Linux/fallback help is a small system-font/resource box with a one-pixel border. The previous custom navy card is removed. Native tooltips do not inherit GhostKeys card/status colors and appear on hover rather than automatically on keyboard focus.

## 1.2.1 Humanise and Settings

Use the same teal primary actions, white cards, slate labels and compact spacing for sender Settings. Pair Receiver IP with SSH Port and Local Port with Receiver Port. Place Receiver token directly above the ports. Remove IP version and Sender IP controls; sender transport uses IPv4. Place Cancel immediately left of Save at the bottom right; Escape cancels. Reuse one dialog while open.

Humanise contains fixed/random character pause intervals, whole-millisecond pause bounds and Introduce typing mistakes/rate. Timing contains WPM/countdown. Apply a blurred 10% alpha shadow to the existing header/About logo without changing its 40/64-pixel dimensions or the brand artwork. Tooltips retain their existing native Mac/Windows behavior and plain Linux fallback.

Timing/Humanise tabs use antialiased rounded shapes with compact padding, deep teal selected state/white text, pale teal inactive state/navy text, and retained ttk focus/keyboard traversal. Selected/unselected tabs have identical spacing and no panel border. The mistake explanation paragraph is removed; its controls and behavior stay intact.

## 1.2.2 corner radii

Use 6px radii for Timing/Humanise tabs and 4px radii for every application action button. Fixed corner regions preserve those radii as controls stretch. Button corner pixels match their parent surface, covering both white cards/dialogs and pale header/footer surfaces. Keep the existing palette, spacing, icons, tooltips and ttk focus/keyboard handling; share and dispose background images with their owning window.


## 1.3.0 launch and update state

Preserve the 6px preference tabs, 4px action buttons and existing palette. An About dot announces a confirmed newer stable release without adding a permanent alert banner. About shows non-blocking check results; automatic checks do not install files. A fresh process starts with only the high-resolution transparent logo, centered at 300px visible height; the final 500ms of a two-second sequence smoothly zooms/fades to the normal window. Native transparency errors skip to the usable main window. Restore does not replay startup. Android’s separate native Compose sender mirrors the same tokens with density-aware sizing and retains the native Android system splash.
