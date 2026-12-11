# iOS Settings fix verification — 10 December 2026

> Historical report. **Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.


Unpublished GhostKeys 2.4.0 candidate; no version advancement, application push, tag or GitHub release.

## Issue and fix

Baseline automated UI tests reproduced immediate Help/Privacy dismissal in both apps. The old sheets were owned by a lazy Form section. Both Settings containers now own one identifiable sheet destination. Independent row buttons prevent competing presentations. Sender initializes the settings draft once, preserving unsaved values across child-sheet visits. QR import errors wait for scanner dismissal before displaying an alert.

Sender Settings now includes a clearly labeled **Pair receiver → Scan receiver QR** row and retains the QR toolbar shortcut. Password, ports and trusted host key remain unchanged by scanning; Save applies the draft. Manual settings entry remains available.

## Executed results

- Final combined simulator UI suite: **7 passed, 0 failed**, iPhone 17 Pro / iOS 26.5.
- Both apps: Help and Privacy remain open through three repeated visits; explicit Close/Cancel returns to Settings.
- Both apps: Privacy Cancel preserves saved consent; saving an unchanged choice dismisses only Privacy.
- Both apps: unsaved connection draft survives Help/Privacy; Settings Cancel leaves active settings unchanged.
- Sender: QR scanner remains open, Cancel returns to Settings and preserves its unsaved draft.
- Existing Sender unit suite: **13 passed, 0 failed**. This result preceded only an accessibility-identifier change in the Privacy Form; transport/parser code was unchanged afterward.
- Both simulator builds and development-signed device Release builds succeeded.
- Both app signatures pass deep/strict verification before packaging and again after extracting the IPA. Receiver keyboard extension included.
- Both role-specific standalone UI-test project specifications generate successfully. Git whitespace checks pass.

During test development, two checks initially selected a background Settings toggle instead of Privacy's foreground control; selectors now scope to the Privacy Form. QR-row verification now scrolls the lazy Form before asserting visibility after dismissal. These were test corrections, not weakened product assertions.

## Remaining validation

The new IPAs have **not been installed on the physical iPhone in this task**; readiness confirmation to save unsent text is pending. Real camera capture, denied-camera permission, physical-device presentation, additional iOS versions and broader cross-platform acceptance remain unverified here. Simulator QR coverage verifies the unavailable-camera fallback and navigation, not optical QR capture. No new end-to-end remote typing benchmark was run for this UI-only change.

No transport, credential storage, typing protocol or receiver keyboard logic was changed by this fix. No certificates, Mac typing preferences or Cloudflare settings were modified.

## Files

Both roles: app SwiftUI entry source, `UITests/*SettingsPresentationTests.swift`, `settings-ui-tests.yml`, `SETTINGS_UI_TESTING.md`, and local `INSTRUCTIONS.md`. Existing unrelated candidate changes remain preserved.

## Signing and publication

Signed development IPAs and exact expiries are recorded in BUILD_CHECKS.json. Sender expires 17 December 2026 at 16:36:37 IST; Receiver/keyboard effective expiry is 16:37:32 IST. A signed test IPA is not permanent App Store distribution.

The coordinated GitHub release remains pending cross-platform testing. These UI fixes and local documentation have not been pushed.
