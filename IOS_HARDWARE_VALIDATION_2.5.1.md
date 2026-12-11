# iOS 2.5.1 physical-device validation — 11 December 2026

**Sender: HARDWARE-TESTED. Receiver: HARDWARE-TESTED, within the scope below.** These are results from the installed stable 2.5.1 applications (build 2005001), not simulator or compile-only results. The device was an iPhone 16 Pro reporting iOS 27.2.1 through Apple's device tool. This is one-device workflow validation, not comprehensive UI, security or platform certification.

## Exact received-text results

| Direction and mode | Source characters | UTF-8 bytes | Result |
| --- | ---: | ---: | --- |
| iPhone Sender → Mac Receiver, Character | 116 | 116 | Exact observed destination match |
| iPhone Sender → Mac Receiver, Batch size 128 | 153 | 153 | Exact observed destination match |
| Mac Sender engine → iPhone Receiver, Character | 51 | 54 | Exact observed destination match |
| Mac Sender engine → iPhone Receiver, Batch size 8 | 27 additional; 78 cumulative | 28 additional; 82 cumulative | Exact observed destination match |

Expected and received UTF-8 text and SHA-256 values are committed in [the evidence directory](docs/validation/ios-2.5.1/) and its [machine-readable results](docs/validation/ios-2.5.1/results.json). The Receiver batch fixture is cumulative, including the preceding Character text. Every expected/received pair was independently compared byte for byte before publication. Source text contains test data only. Spaces, repeated spaces, line breaks and the Unicode characters in the Receiver fixture were preserved, with no missing, duplicated or changed characters.

## Transport and test boundary

- **iOS Sender:** the actual installed Sender GUI connected through pinned, authenticated native Mac SSH to the installed Mac Receiver. A disposable native macOS text view captured the destination text under the Receiver's focus safeguards. This run used the USB developer IP network because normal Wi-Fi was unavailable at that stage; it did not emulate USB HID. The two exact-text tests passed before the later Receiver run and were reused without repeating them.
- **iOS Receiver:** after Wi-Fi became available, the actual installed Receiver companion verified relay access and its selected custom keyboard typed into the app's disposable keyboard-preview field. The installed Mac Sender engine and transport connected through a temporary authenticated loopback-only SSH fixture, restricted to the published relay. The iPhone's relay connection used Wi-Fi and normal HTTPS certificate validation, with separate sender and keyboard tokens. The Mac Sender GUI Start button was not exercised in this direction. This is the supported relay architecture; there is no SSH server on the iPhone.
- **Provenance:** tested Sender source `17d797c43d68d2a2347454ab424cdac929085a3d`; tested Receiver source `85b5422fcaa9bb0c3d7cb3520a9097726e288cdc`. The subsequent documentation commits do not alter these runtimes or existing release assets.

## Controls and measured observations

Receiver Batch used random pauses and mistake correction at a configured 100% rate. Pause/resume passed: six acknowledged-count observations stayed unchanged while paused, then typing resumed and the final field matched. Disarm rejected a new typing session; the keyboard's Remote input was disabled at completion. Sender connection, arming and the two typing modes completed through the actual installed app; the test disconnected afterward.

The Receiver Character fixture took 6.381 seconds. Its additional Batch fixture took 6.393 seconds, including the deliberate pause/resume check. These short functional-test measurements are not maximum-throughput, battery or Cloudflare benchmarks. Random-pause configuration and final-output behavior were exercised; no statistical distribution of pause durations is claimed.

## Cleanup verified

- Temporary profile absent from iPhone VPN & Device Management; its root absent from Certificate Trust Settings.
- Original iOS Sender connection fields and all saved preferences restored and semantically compared with the pre-test backup. Existing credentials remained private; no user secrets are published here.
- Receiver and keyboard temporary session memory cleared. Selected keyboard permissions and Apple development trust retained.
- Temporary UI-test runner uninstalled; test SSH, HTTPS and profile-download services stopped with no remaining test-port listeners; temporary TLS/SSH keys, credentials and isolated state deleted.
- Production Sender and Receiver remain installed at 2.5.1 and were relaunched. No production source, release tags, historical assets, website deployment or Cloudflare configuration changed for this validation.

## Still unverified

The hardware-untested classification is closed for these two 2.5.1 roles' documented workflows. This does not claim fresh coverage of every control or target application. Physical QR-camera capture, permission-denial paths, VoiceOver/font scaling, extended background/reconnect/soak behavior, broad iPhone/iPad/OS matrices, resource/battery profiling and updater/rollback acceptance remain outside this run. Active Stop and stale-session replay rejection were not newly tested here; older dated reports retain their original scope. The Receiver's maximum batch size was not retested; the fresh Receiver fixture used size 8.

Development-signed IPAs still require the registered device, Developer Mode and developer trust, and expire with their embedded profiles. Hardware testing does not extend validity or make them App Store distributions. A new private relay needs its own trusted HTTPS setup; the temporary test trust and endpoints were deliberately removed. Never bypass SSH host verification or TLS validation.
