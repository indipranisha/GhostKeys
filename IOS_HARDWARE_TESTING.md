# iOS hardware testing

## 2.4.0 coverage boundary

Core physical iOS typing evidence refers to the previously tested runtime. The refreshed 2.4.0 companion UI/update indicator and keyboard local controls require fresh physical validation; simulator/protocol checks are recorded separately in TEST_REPORT.md.

# iOS validation status

Core physical end-to-end workflows passed on 7 December 2026 for both iOS apps: exact Character and Batch/Humanise output, pause/resume, and connection controls. Receiver Stop, stale-session rejection and disarmed rejection also passed. The iOS Sender Done-control fix passed the physical workflow and seven simulator regressions. See the sender-ios and receiver-ios branches for the detailed reports. These results do not certify every target application, extended lifecycle, accessibility or performance limit. Development-signed iOS packages are registered-device-only, not App Store/TestFlight distributions.
