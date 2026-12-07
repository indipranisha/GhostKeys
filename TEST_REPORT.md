# iOS receiver transport test report

Local Xcode 26.6 / iOS 26.5 SDK: Debug and Release simulator builds passed. Unsigned Release generic iOS device compilation also passed. The Release simulator app installed and launched on iPhone 17 Pro / iOS 26.5. No Apple code-signing identity or physical phone is available, so no installable physical-iPhone IPA was produced.

Seven Python relay tests passed: unavailable keyboard, command acknowledgement/re-delivery, missing acknowledgement cleanup, exclusive keyboard lease, invalid token/operation rejection, and certificate-validated HTTPS integration with the production Swift protocol engine and a fixture sink. A separate Swift protocol executable passed Space/Return preservation, correction, counters, arming, client ownership, lease expiration and session rejection assertions.

Live simulator UI testing enabled the keyboard and Full Access, verified local keys with repeated spaces and Return, imported disposable relay settings through iOS's normal paste permission, and connected the real keyboard URLSession client to a local HTTPS relay. The fixture's temporary CA was trusted only in the simulator. Live commands connected, armed, began a session, typed `A  B\nC`, corrected `x` to `d`, stopped and disconnected. The actual host text field showed exactly `A  B\nCd`; replies reported 7 characters, 3 words and 7 text bytes. After leaving the app, a connection attempt was rejected once the keyboard lease expired. No personal text or credential was used.

The final arm/disarm idempotence adjustment passed the protocol suite and final Release simulator rebuild. Native simulator insertion was tested before that small adjustment. API replies acknowledge proxy calls, not host-app persistence. Existing desktop SSH forwarding tests are prior evidence, not a newly executed full SSH-to-iPhone test.

Open gates: physical iPhone/iPad installation and SSH→relay→keyboard interoperability, signing/provisioning, secure-field/OEM app variation, extensive reconnect and focus-change cycles, accessibility/font-scale matrix, long-duration resource and battery assessment, and high-WPM benchmarks. This is a test candidate, not stable mobile acceptance. See TRANSPORT_SETUP.md.

Local-network privacy follow-up: Apple's TN3179 requires the usage description on the containing app, not the extension. The description was moved accordingly, and the companion app now has an explicit foreground HTTPS health check so iOS can request Local Network permission before the extension connects. The authenticated health endpoint does not claim the keyboard lease; a test verifies that separation. Native probe validation tests reject HTTP, URL credentials, paths, queries and invalid tokens before any network request. Final Release simulator compilation and app Info.plist validation passed. The actual physical-device permission prompt remains untested; simulator localhost networking does not prove it. Test 2 supersedes Test 1's permission setup.

Arming lifetime: controllers now share a process-level receiver engine, so recreating a keyboard controller does not itself clear arming. Existing protocol assertions verify arming survives disconnect. OS extension-process termination still clears memory and requires rearming. Full physical lifecycle acceptance remains open.

## Current publication evidence

Earlier dated results are historical. [Current physical validation, cleanup and remaining acceptance gates](IOS_PUBLICATION_2.3.0.md) supersede earlier statements that no signing identity or phone is available.
