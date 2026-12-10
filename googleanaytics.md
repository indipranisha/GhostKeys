# GhostKeys application usage metrics

Status: hosted collector and all ten reporting routes verified on 10 December 2026. The endpoint is configured in the ten **local, unpublished candidates**. Metrics remain **off by default** and require Settings → Privacy → Save. Existing installed/released applications and saved consent choices were not changed. The coordinated GitHub release remains pending cross-platform testing.

## Data and consent

Optional events are app_open, connected, disconnected, armed, disarmed, typing_complete and coded_failure. Not every event is implemented on every platform. Only documented diagnostic codes are accepted for failures. Payloads exclude editor text, clipboard, passwords, tokens, QR contents, destination IPs, hostnames, usernames, raw exceptions, advertising IDs and contact information. The consent identifier is random; the collector deterministically converts it to Google's positive numeric-pair client_id format. It is separate from website cookies and does not join website visitors to app users.

Save applies a consent draft; Cancel does not. Opt-out deletes the local identifier, and a later opt-in creates a new identifier. A request already in flight cannot be recalled. Users can read the full [application privacy notice](https://ghostkeys.prateekdubey.in/privacy-apps.html).

The hosting provider processes normal connection metadata, including the source IP. Standard hosting logs may retain metadata. The collector stores only keyed address/identity digests and short quota counters outside the public website. PHP counters reset when the next request opens a new one-minute window; the file can remain while idle. Request bodies and Google secret-bearing upstream URLs must not be logged. Existing Analytics retention, timezone and currency were not changed. Advertising user-data and advertising personalization consent are denied in collector requests.

## Offline and resource behavior

Clients dispatch asynchronously, allow at most one in-flight attempt, rate limit to one event per three seconds and use one-second network limits. They reject redirects and drop offline failures silently. There is no persistent event queue, backfill or retry; analytics never gates authentication, arming or typing. The PHP collector makes one upstream attempt with a 2.5-second total bound and can finish that already-accepted request if the app closes its one-second request. It does not retry or replay it. Delivery is best-effort, not lossless.

A live desktop smoke check measured the event-call return at 0.366 ms; a real refused-loopback network check returned in 0.227 ms. Both workers finished quietly and opt-out erased their temporary identity. These are function-level observations on this Mac, not cross-platform CPU, battery or startup benchmarks.

## Reporting streams

The existing GhostKeys property 567801350 and website stream G-DEWCFT7402 were preserved. Ten distinct custom-event Web reporting streams route the app's coded metrics; enhanced measurement is disabled on all ten. These are not Firebase SDK app streams and do not promise complete native app lifecycle, active-user or engagement reporting. In the verification report, event counts were visible while active users remained zero.

| Branch | Stream ID | Public Measurement ID |
|---|---|---|
| receiver-android | 16519076832 | G-BNH8YHM55R |
| receiver-ios | 16519018510 | G-FN0PNLECNZ |
| receiver-linux | 16519086022 | G-M3D0Q3SVJW |
| receiver-macos | 16519050891 | G-6XM3TSVWKN |
| receiver-windows | 16519070667 | G-0NY6DTRKMT |
| sender-android | 16518876691 | G-D8EC6PBDQJ |
| sender-ios | 16519031677 | G-8G5BXXKPGR |
| sender-linux | 16519077505 | G-NEKW78DW62 |
| sender-macos | 16519042619 | G-5CHLP9EFQB |
| sender-windows | 16519079570 | G-JBFEG6JEL7 |

## Protected deployment

Public endpoint: `https://ghostkeys.prateekdubey.in/telemetry/index.php`.

The PHP adapter is deployed beneath the existing website. The hosting account's `ghostkeys-metrics-private` directory is outside all website document roots, mode 0700. Its `streams.json` mapping is mode 0600. It contains one Measurement ID and private Measurement Protocol key per role/platform. Keys were entered directly into the hosting editor and verified after a fresh reload. They were never written to a local workspace, public archive, app package, GitHub file or chat output. The editor containing keys was closed. Public Measurement IDs are not secrets.

The shared host cannot run its advertised Python selector because Apache Passenger is unavailable, so the verified PHP adapter is the deployed implementation. A Python WSGI reference remains in `tools/metrics-collector` on sender-linux. Both adapters enforce strict branch/event/code allowlists, a 1 KB body bound and quotas. The endpoint is an aggregate-metrics receiver, not an authenticated application-control API. Hosting-level abuse protection remains relevant.

Temporary public validation scripts and deployment archives were moved to recoverable hosting Trash after verification. No unrelated website files, DNS or Cloudflare configuration were changed. The new privacy notice and Help pages reuse the existing website tag.

## Executed verification

- Google strict `/debug/mp/collect` validation: HTTP 200 with empty validationMessages for all ten streams after fixing the client_id format.
- Google Realtime → app_open → branch: all ten distinct branch values observed, one processed test event per branch at the verification snapshot. This establishes processing beyond merely receiving HTTP 204. Fifteen independent app_open fixtures were dispatched during diagnosis; ten were visible at that snapshot. Best-effort requests can be dropped or delayed. One additional coded-failure fixture was used for the client smoke check.
- Live hosted endpoint: valid synthetic requests returned empty 204; invalid/private payloads and GET returned 400; 1025-byte payload rejected with 413; private configuration and quota URLs returned 404.
- Actual hosting checks: PHP supported, cURL available, private directory 0700, private file 0600, ten configured routes.
- Local reference tests: nine Python checks passed, PHP harness passed all ten routes/codes/quotas/no-replay checks, and four real loopback PHP HTTP tests passed.
- Android emulator profile/consent tests passed before endpoint activation; their storage/consent implementation is unchanged. Final endpoint builds, unit tests and lint passed. iOS simulator tests/builds and desktop suites were rerun after endpoint activation. Physical device/offline acceptance and native Linux/Windows testing remain release gates.

The validation service does not validate private-key correctness and does not populate reports; the separate Realtime check was therefore required. See [Google validation guidance](https://developers.google.com/analytics/devguides/collection/protocol/ga4/validating-events) and the [Measurement Protocol reference](https://developers.google.com/analytics/devguides/collection/protocol/ga4/reference?client_type=gtag).

## Viewing the reports

Open [GhostKeys Realtime](https://analytics.google.com/analytics/web/#/a418928630p567801350/realtime/overview). In Event count, open app_open, then branch; use pagination to see all ten values. The same drill-down can inspect error_code on coded_failure. Realtime covers a rolling 30-minute window, so synthetic validation events disappear from that view as they age. Long-term reports process separately. Distinguish the website stream from the ten application streams; use stream names/IDs when filtering reports. Active-user and engagement metrics are not supplied by this minimal coded-event integration.

## Developer checks and operation

From sender-linux `tools/metrics-collector`, run `python3 -m unittest -v`. In `php`, run `php -l collector.php`, `php collector_test.php` and `python3 -m unittest -v test_http` with PHP on PATH. The local HTTP harness binds only to loopback, contains no live key, and stops afterward.

To rotate a Google key, update the private hosting mapping only; never put it in client code. Preserve consent defaults and test routing and opt-out again. To suspend new collection, remove the endpoint from future candidates or disable forwarding on the server without disrupting typing. Keep keys private and do not enable verbose upstream URL logging.

## Lifecycle event coverage in the unpublished candidate

All ten app roles expose opt-in app_open. Desktop and Network-mode Android/iOS Senders report acknowledged connection changes and arming changes where observable; successful Network sends can report typing_complete. Desktop/Android Receivers observe connection and arming transitions, without inferring completion from a Stop request. iOS Receiver companion reports app_open only: relay setup verification does not establish the keyboard extension's connection state. Error events are emitted only from instrumented coded diagnostic paths; not every failure produces a reporting event.

The event allowlist is not a promise that every platform emits every event. Throttling, opt-out, foreground/process lifetime and offline dropping can suppress events. Android throttling is shared by instances within the process. These reports are optional usage samples, not acknowledged text statistics or a lossless audit log. No text, clipboard, destination, secret or raw exception body is added.
