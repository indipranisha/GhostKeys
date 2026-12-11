# iOS hardware testing

**Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

The blanket hardware-untested label is closed for these two installed 2.5.1 roles. Signing limits and untested scenarios remain explicit in the current report.

## iOS hardware-validation coverage

Both installed iOS 2.5.1 apps are **hardware-tested within the following scope** on one iPhone 16 Pro reporting iOS 27.2.1:

| Role | Exact received text | Tested path |
| --- | --- | --- |
| iOS Sender | Character: 116 characters; Batch size 128: 153 characters | Installed Sender GUI → pinned Mac SSH over the USB developer IP network → installed Mac Receiver → native macOS text field |
| iOS Receiver | Character: 51 characters; Batch size 8: 27 additional / 78 cumulative | Installed Mac Sender engine → temporary restricted SSH fixture and relay → Wi-Fi HTTPS → actual iPhone keyboard preview |

Receiver Batch pause/resume, mistake correction, random pauses and disarmed rejection passed. Expected/received text, byte counts and hashes are in [the validation report](IOS_HARDWARE_VALIDATION_2.5.1.md). Temporary certificate trust, credentials, services and test helpers were removed, and the original Sender preferences restored.

This is not certification of all controls, third-party target apps, iPhone/iPad models or iOS versions. Physical QR-camera capture, accessibility/font scaling, long background/reconnect/soak testing, resource/battery profiling and update/rollback acceptance were not covered. Active Stop and stale-session replay rejection were not newly exercised in this run; the Mac Sender GUI Start button was not used for the Receiver direction. There was no new Cloudflare benchmark. Development IPAs remain registered-device, expiring builds; the Receiver still requires a trusted HTTPS relay, its selected custom keyboard and Full Access. The USB developer IP path was network transport, not USB HID. Other platforms' test status is unchanged.

## Historical records

The dated statements below retain their original scope; they are not the current 2.5.1 hardware status.

#### 2.4.0 coverage boundary

Core physical iOS typing evidence refers to the previously tested runtime. The refreshed 2.4.0 companion UI/update indicator and keyboard local controls require fresh physical validation; simulator/protocol checks are recorded separately in TEST_REPORT.md.

### iOS validation status

Core physical end-to-end workflows passed on 7 December 2026 for both iOS apps: exact Character and Batch/Humanise output, pause/resume, and connection controls. Receiver Stop, stale-session rejection and disarmed rejection also passed. The iOS Sender Done-control fix passed the physical workflow and seven simulator regressions. See the sender-ios and receiver-ios branches for the detailed reports. These results do not certify every target application, extended lifecycle, accessibility or performance limit. Development-signed iOS packages are registered-device-only, not App Store/TestFlight distributions.
