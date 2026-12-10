# Renewed GhostKeys iOS development builds

Version **2.4.0**, signing-only renewal on 10 December 2026. Application functionality and bundle identifiers are unchanged. No GitHub commit, push, version bump, tag or release was made.

| Build | Download | Effective expiry (IST) |
|---|---|---|
| Sender | `GhostKeys-sender-ios-2.4.0-RENEWED-DEVELOPMENT.ipa` (local test artifact) | 17 December 2026, 16:36:37 IST |
| Receiver | `GhostKeys-receiver-ios-2.4.0-RENEWED-DEVELOPMENT.ipa` (local test artifact) | 17 December 2026, 16:37:32 IST |

## Maximum validity

Only the free **Personal Team** is available in this Xcode account. Apple-issued profiles last exactly seven days from issuance; this is the maximum available for this team. Development signing has no unlimited-expiry option. Paid Developer Program development profiles typically permit longer validity, usually up to a year, but paid membership was not purchased or assumed here. App Store distribution uses a different signing lifecycle; these are development IPAs, not App Store/TestFlight packages.

[Apple Personal Team limits](https://developer.apple.com/help/account/basics/about-your-developer-account) · [Apple provisioning validity](https://developer.apple.com/documentation/technotes/tn3125-inside-code-signing-provisioning-profiles)

## Verification and installation

All three profiles were reissued by Apple: Sender, Receiver and Receiver keyboard extension. Each profile was checked for issuance, seven-day validity, registered device and a certificate valid beyond the profile. Effective app expiry is the earliest expiry of its app/extension profiles. Both applications passed deep/strict code-sign verification and the same check after IPA extraction. Sender required a clean rebuild to refresh its resource seal after the incremental signing pass; the invalid intermediate was never installed or packaged.

See RENEWED_SIGNING_CHECKS.json for exact UTC/IST dates and SHA-256 values, DEVICE_CHECKS.json for actual installation/launch results, and SHA256SUMS.txt for file verification. Fresh profiles do not establish new end-to-end functionality results: prior unchanged-code results remain applicable and the coordinated cross-platform release gates remain open.

The IPAs work only on the registered iPhone. Use the role's SIGNED_INSTALL.md, or extract the IPA and install its Payload application with Xcode/CoreDevice. Do not uninstall the existing app before an update; its data should remain associated with the unchanged bundle identity. Profile renewal must be repeated before expiry while using this signing method. A normal rebuild can reuse an older valid profile, so always inspect the actual embedded app and extension expiry rather than assuming a build refreshed it.

No signing private key is included. Original cached profiles and previous candidate IPAs were preserved. No temporary HTTPS trust certificate was created, no Cloudflare configuration was changed and the GitHub release remains pending.
