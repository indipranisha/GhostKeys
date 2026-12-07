# iOS hardware testing

## 2.4.0 coverage boundary

Core physical iOS typing evidence refers to the previously tested runtime. The refreshed 2.4.0 companion UI/update indicator and keyboard local controls require fresh physical validation; simulator/protocol checks are recorded separately in TEST_REPORT.md.

# iOS hardware testing status

**Core physical end-to-end validation: PASSED on 7 December 2026.** Both installed, development-signed 2.3.0 apps were exercised on the connected iPhone 16 Pro. The previously open Sender exact-destination gate is now closed for the tested vectors.

- Sender → native Mac text field: 49 Character-mode and 27 Batch/Humanise characters matched exactly. Pause/resume, arming/disarming and disconnection passed; 20 corrections were observed and the paused interval had no native events.
- Mac Sender → iOS Receiver keyboard preview: 51 Character-mode and 27 Batch/Humanise characters matched exactly. Pause/resume, Stop, stale-session rejection, disarmed rejection and Remote disable passed through pinned SSH and certificate-validated HTTPS.
- Sender keyboard dismissal was repaired and validated on the signed installed app. Seven simulator regression tests also passed.

See [detailed results and limitations](TEST_REPORT.md). These core results supersede earlier hardware-untested statements for the tested workflows. They do not certify all third-party target apps, long background/reconnect cycles, accessibility or performance limits. Earlier iOS prereleases remain historical publications. The coordinated 2.3.1 release includes the same tested runtime with updated version metadata; the phone packages retain Personal Team distribution restrictions. Personal Team provisioning remains limited to registered devices and may expire.
