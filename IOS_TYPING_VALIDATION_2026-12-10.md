# Physical iOS Sender → Mac Receiver typing — 10 December 2026

## Executed result

**PASS**, using the installed development-signed GhostKeys iOS Sender 2.4.0 candidate on the connected iPhone 16 Pro, its saved SSH login/token/pinned Mac host key, and the running regular Mac Receiver over LAN. No temporary SSH receiver, transport stub, simulator or mocked keyboard was used for the end-to-end typing.

| Mode | Source characters | Received characters | Exact UTF-8 comparison |
| --- | ---: | ---: | --- |
| Character | 116 | 116 | Pass |
| Batch, maximum size 128 | 153 | 153 | Pass |

Repeated spaces, Return/newlines, ASCII letters, numbers and punctuation matched exactly. Both source/received SHA-256 pairs match in RESULTS.json. The 153-character Batch source crossed a 128-character batch boundary. Each source was independently verified in the iPhone editor before sending.

The physical Xcode UI test passed (87.872 seconds for all UI setup, connection, two sends and cleanup; this is **not** a measured typing throughput benchmark). Requested speed was 400 WPM with a 5000ms countdown and pause interval 0. This task did not measure WAN/Cloudflare throughput, test optical QR capture or exercise Unicode, random pauses, corrected mistakes, Stop or pause/resume. Prior tests for unchanged functionality are separate evidence.

## QR cleanup

Removed the duplicate Pair receiver / Scan receiver QR row from Sender Settings. Kept the toolbar scanner icon, with the same accessibility label and stable test identifier. The physical test asserted exactly one QR-scan button. The existing scanner/pairing implementation and SSH verification were preserved.

## Safety and cleanup

A dedicated blank native Mac text window captured the actual received text after each change; no existing document was overwritten. Only that test window disabled automatic punctuation and replacement, through per-app settings. Global Mac typing settings and Cloudflare configuration were unchanged. A host-side gate verified the disposable target had focus before releasing each send. Receiver focus safeguards remained enabled. The test disarmed the Receiver and disconnected afterward and restored the saved batch size/mode.

No implementation issue was found in either exact-text send. The only application code change in this task was removal of the duplicate QR row and moving its identifier to the surviving toolbar control. Signed device and simulator builds succeeded; package signatures passed deep/strict verification before packaging and after IPA extraction. Full unchanged unit/menu suites were not unnecessarily repeated; the preceding 18-unit-test result and two Settings draft/navigation tests remain applicable except that the QR control now lives only in the toolbar. This task directly checked that control's physical presence/count.

## Distribution boundary

The revised signed Sender is installed on the iPhone. A development IPA and hashes are provided locally; its exact expiry is in BUILD_CHECKS.json. Version metadata remains 2.4.0. No application changes, tags or release assets were pushed to GitHub. The coordinated GitHub release remains pending cross-platform acceptance.
