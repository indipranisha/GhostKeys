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
