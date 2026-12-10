# GhostKeys iOS icons and QR settings fix — 10 December 2026

## Status

Unpublished 2.4.0 candidate. Both development-signed updates were installed in place and launched successfully on the connected iPhone 16 Pro. No application version, GitHub branch, release tag or published release asset was changed. Coordinated release remains pending cross-platform testing.

## Diagnosis

Sender had no asset catalog despite an AppIcon build setting. Receiver's AppIcon set contained no images. Both now have a compiled, opaque 1024px Home Screen app icon derived from the existing brand geometry and a high-resolution transparent in-app logo.

The phone's saved Sender profile had no trusted SSH host key. QR v1 carries IP, username and receiver token only; passwords, ports and SSH trust are not imported. The older Settings view could also reload its saved model when returning from the scanner and discard the scanned draft. The one-time draft initialization from the preceding Settings fix is retained.

## Changes

- New Sender asset catalog and populated Receiver catalog; project and XcodeGen specifications agree on AppIcon. In-app image lookup now resolves a high-resolution catalog image.
- Explicit pre-connection validation for destination, ports, username, password, SSH public key and token format. Missing/invalid/changed trust maps to GK-HOSTKEY-1014, separate from token rejection.
- Host-key pinning remains mandatory. No blind acceptance, automatic key replacement or private-key handling was introduced.
- Token validation rejects whitespace/header injection and unsupported characters without logging the value.
- QR profile application changes only IP and username while retaining ports and trust. Exact scanned token persistence is covered by tests. The existing password is preserved by scanner/save flow.
- Explicit server authentication/input codes take precedence over incidental keywords in a message; diagnostics do not echo private values.
- Local instructions and error-code guides explain first-time public-key verification and QR limits.

## Executed checks

- Sender simulator unit suite: **18 passed, 0 failed**, including five new icon, validation and QR-persistence checks.
- Targeted Sender simulator UI regression: **2 passed, 0 failed** (scanner Cancel and unsaved settings across child sheets).
- Both simulator builds and both signed device Release builds succeeded.
- Both signed app bundles contain CFBundleIcons → AppIcon, Assets.car and generated icon PNGs. The 1024px AppIcon has no alpha channel.
- Both app signatures pass deep/strict verification before packaging and after IPA extraction, including the Receiver keyboard extension.
- Both applications installed in place and launched on the physical iPhone.
- Physical Sender → Mac handshake test: **1 passed**. It verified that the destination was this Mac (192.168.1.2, SSH port 22), entered only its directly read public host key when the trust field was empty, saved, observed Network Connected, then explicitly disconnected. Existing password and token were used unchanged. It did not arm or send any keystrokes.
- The first physical automation attempt failed to locate the key field because the helper queried a text view; the control is a text field. Correcting that helper selector produced the successful physical run. No credentials were changed by the failed attempt.
- Existing seven Settings presentation regressions passed in the preceding task; the two affected Sender draft/navigation cases were rerun for this change.
- Git whitespace checks and project-file syntax validation passed.

## Limits

No physical optical QR capture or remote typing was performed in this task. QR parsing/application/persistence and simulator scanner navigation were tested; the physical saved credential/token handshake passed. No claims are made about a new full cross-platform acceptance pass. The application remains a development-signed test build with expiring profiles; see BUILD_CHECKS.json for exact expiry.

## Files

Sender: Sources/SSHTransport.swift, Sources/GhostKeysSenderApp.swift, Tests/CredentialPersistenceTests.swift, Resources/Assets.xcassets, GhostKeysSender.xcodeproj/project.pbxproj, project.yml, scripts/render_ios_icons.swift, ERROR_CODES.md and INSTRUCTIONS.md.

Receiver: AppSources/GhostKeysReceiverApp.swift (safe diagnostic classification), Resources/Assets.xcassets, project.yml, scripts/render_ios_icons.swift, ERROR_CODES.md and INSTRUCTIONS.md.

All pre-existing unrelated changes were preserved. No stored credentials, profile aliases or editor data were exported into this report. Cloudflare configuration, Mac punctuation settings and trust certificates were not changed.
