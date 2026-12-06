# Debian sender → macOS receiver performance validation

2026-12-06. Local implementation only; version unchanged. No release, Cloudflare configuration change, or installed app replacement.

## Design

Linux ReceiverClient now keeps a persistent HTTP/1.1 connection per worker thread, reusing its SSH forwarding channel. Playback and control use separate connections. Idle sockets expire proactively before sending a new request. No request is automatically retried following an ambiguous acknowledgement. Proxy environment settings cannot redirect loopback HTTP.

The Mac advertises `paced_batch_v1`. Linux uses it only at 240–800 WPM with pause frequency zero and mistakes disabled. All other configurations and older receivers retain the existing character path. A batch contains at most 16 characters with at most 250 ms planned emission span (sender uses 240 ms). Only one batch is in flight. Pacing runs on the Mac and includes processing time. Authentication, sender ownership, ordered session cursor, arming and focus remain enforced. Every character checks Accessibility permission and destination identity. The receiver releases its input lock between characters, allowing Stop, Disarm, Disconnect and token rotation to interrupt. A 750 ms runtime guard stops further emission on a stalled batch. Native calls already executing cannot be preempted.

Partial acknowledgements identify the exact applied prefix; uncertain/malformed acknowledgements abort without replay. Live highlighting advances after batch acknowledgement, so it can lag by one bounded batch. Pause finishes the in-flight batch then pauses at the acknowledged cursor. Stop sends a separate control request; network latency still affects cancellation arrival.

## Measured isolated results

Fixture: `" ".join(["word"] * 65 + ["key"] * 35)`, exactly 100 words / 464 characters, SHA-256 `36c90fabffc4b8dfdb01161f14b6df7f5825b4ca25756f10059f9da045c044fc`. Original user benchmark wording was unavailable; this replacement is reproducible but is not claimed to be the identical original text.

Actual Paramiko SSH transport and actual Mac Gate/HTTP handler ran locally with a recording backend. Delays were injected in the fixture, not measured Cloudflare RTT. Baseline source: sender 1fa8339, receiver b2d6f34. Single runs, not statistical confidence intervals.

| Test | Old first→last emission | New first→last emission | New total transmit | Exact |
| --- | ---: | ---: | ---: | --- |
| Loopback, no injected delay | 11.005 s | 9.384 s | 9.388 s | Yes |
| 100 ms/request + 50 ms/channel setup | 86.169 s | 12.312 s | 12.631 s | Yes |
| 200 ms/request + 50 ms/channel + 2 ms simulated emit | Not run | 14.828 s | 15.454 s | Yes |

Old: 468 HTTP requests / 469 SSH channels including probe. New: 33 requests / 2 channels including probe, with 29 typing batches. At the matched 100 ms/request scenario, old mean channel setup 57.58 ms, HTTP request 165.93 ms; new mean channel setup 60.55 ms, HTTP request 374.39 ms (includes receiver pacing for a whole batch). New mean handler time 370.96 ms includes injected delay and pacing, not pure processing. Recording-backend emission approximately 0.003 ms; this is **not Quartz typing performance**. Separate native `check+focus` profiling averaged 1.567 ms over 100 calls; no real key events were posted. Raw results: [PERFORMANCE_RESULTS.json](PERFORMANCE_RESULTS.json).

## Acceptance status and limitations

The ≤20 s target passes the isolated recording-backend scenarios. Real Debian LAN → Mac TextEdit and real Cloudflare → Mac TextEdit acceptance remain **NOT VERIFIED**. No accessible Debian endpoint/credentials or original benchmark file were available. Existing live Mac sender/receiver were preserved; no live Cloudflare/WARP configuration was changed. Reported old LAN 35.96 s / Cloudflare 76.07 s results remain user-reported, not independently reproduced here. There is no guarantee for arbitrarily high RTT, overloaded hosts or slow destination apps.

## Exact real-endpoint retest

1. Deploy these modified source files to separate test checkouts on Debian and Mac, using their existing environments and authenticated SSH settings. Update both endpoints; reconnect to negotiate `paced_batch_v1`. Do not alter the working Cloudflare route or expose the receiver listener.
2. Create the replacement fixture on Debian: `python3 -c 'from pathlib import Path; Path("benchmark-source.txt").write_text(" ".join(["word"]*65+["key"]*35))'`. Prefer the original 464-character file if available, and record its hash.
3. Set 800 WPM, pause frequency 0, mistakes off. Paste source exactly. Open a new **plain-text** TextEdit document, disable automatic substitutions, arm receiver, start with sufficient countdown to focus that document.
4. Record screen/video or use a monotonic external timer. Measure first visible character to final character, excluding countdown and connection setup. Save UTF-8 as `benchmark-received.txt` without adding a newline. On a machine holding both files run `cmp benchmark-source.txt benchmark-received.txt` and `shasum -a 256 benchmark-source.txt benchmark-received.txt`. Pass only if exact and ≤20 seconds.
5. LAN comparison: Debian on the Mac LAN, WARP off as in the established guide. Cloudflare acceptance: Debian on a separate network, existing WARP connection on; verify the corresponding Cloudflare Gateway Network log. Do not count an unverified local route as a tunnel result.
6. Repeat three times each, recording versions/source revisions, elapsed times, hashes, route evidence and errors. Separately exercise Stop, Disarm, focus change, pause/resume and interrupted acknowledgements. After an ambiguous acknowledgement inspect destination text manually; never blindly resume/replay.

## Reproduce isolated profiling

Linux sender includes `tools/profile_transport.py`. Set `GHOSTKEYS_SENDER_SOURCE` and `GHOSTKEYS_RECEIVER_SOURCE` to these checkouts; run with the existing Python environment containing Paramiko and Tk:

```sh
python tools/profile_transport.py --request-ms 100 --channel-ms 50 --output profile.json
```

Optional `--emit-ms 2` simulates backend cost; it does not emit real keystrokes. The fixture uses ephemeral loopback listeners, a temporary verified SSH host key and test-only credentials. It never connects to production endpoints or changes stored sender credentials.

## Regression validation

Final `python -m unittest discover` runs on this Mac: Linux sender **88 tests, 84 passed / 4 skipped**; Mac receiver **81 tests, 76 passed / 5 skipped**. Skips cover unavailable Linux X11/native tray and Windows-specific tests/role assets, not a claim of native Debian execution. No final failures. `git diff --check` and Python compilation passed.

Added regression coverage: batch text/order, cursor duplicate rejection, invalid batch prevalidation, per-character focus change, concurrent batch rejection, pacing floor, Stop/Disarm/Disconnect interruption, wrong owner/token, authentication on a reused HTTP connection, persistent socket reuse, proactive idle expiry, no replay after dropped acknowledgement, negotiated chunking, partial acknowledgement abort, and legacy humanisation/low-speed fallback. Existing suites cover credential protection, host-key verification, exact whitespace, controls, lease expiry and corrected mistakes.

No release/tag/push/version bump performed. Changes remain local and reviewable. Raw benchmark fixtures and documents contain only synthetic test data; production credentials are not logged.

## Follow-up user benchmark and deployment check

User reported another 100-word / 464-character test: LAN 15 s, Cloudflare 92.11 s. LAN meets the elapsed-time target; Cloudflare does not. Exact-output comparison and application source revisions were not provided, so these are reported timing results, not an accepted optimized-path benchmark.

Read-only inspection after the report found the live Mac receiver process running `~/.local/share/ssh-hid-keyboard/receiver.py` on loopback port 8765. That installed file has neither `paced_batch_v1` nor the batch handler; the modified project checkout has both. Consequently, this installed receiver cannot negotiate receiver-paced batching, regardless of whether the Debian sender has been updated. If this Mac was the test destination, the run was not testing the new batch path. No application was restarted or overwritten during diagnosis.

Before another performance run, install the modified source on **both endpoints**, quit/reopen the Mac receiver, quit/reopen the Debian sender, and disconnect/reconnect to renegotiate capabilities. These changes have not been pushed or released, so a normal GitHub update does not fetch them. Verify the installed receiver source advertises `paced_batch_v1`, and the installed Linux sender contains the batch branch. Then use 800 WPM, frequency zero, mistakes off, and the retest procedure above. If Cloudflare remains slow on the confirmed batch path, capture per-request/channel timings before changing batch limits or network configuration.

## Installed endpoint test, 2026-12-06

Installed modified receiver.py into the Mac's existing environment, backed up the previous file, and restarted the receiver. Authenticated capability probing confirmed `paced_batch_v1`. Installed modified connection.py and linux_sender.py on Debian 192.168.1.22, backed up previous files, restarted the sender, and checked SHA-256 equality with the reviewed source. The Debian checkout also contains these two changes, preventing its older checkout from silently reinstalling the pre-optimisation files. Settings and keyring credentials were preserved.

A real Debian → Mac LAN run using the installed sender's transmit function, authenticated SSH forwarding, installed Mac receiver and Quartz emission took **9.423729252 s total transmit** (including begin/stop acknowledgements). Receiver acknowledged 100 words / 464 characters. User confirmed the text appeared and they cleared it before comparison. Therefore actual destination equality remains **unverified**. Native fixture starts with `Word` to match TextEdit's automatic initial capitalization; SHA-256 `0719e432c4cae7bf7209dcd0d2ae1839511cce1a618bff98fb2a7c5f3159ac02`. WARP was disconnected and route used wlp3s0 directly. This is a real LAN timing, not Cloudflare, and includes native Quartz input rather than the recording backend. A repeat was interrupted by focus changes; it is not counted as a pass.

Five new transport regression tests passed on the actual Debian machine. User then chose to test manually. Pending automated benchmark was stopped and its receiver connection released. Both GUI apps remain available. WARP remained disconnected; no Cloudflare configuration was changed, no Cloudflare benchmark was executed, and no release/version change was published. Manual Cloudflare timing and exact-output comparison remain outstanding.

## User-confirmed previous protocol acceptance

User reported LAN **8.62 s**, Cloudflare **19 s**, 100 words / 464 characters, then explicitly confirmed exact output on both paths with no missing, duplicated or changed characters. This meets the target for the previous bounded plain batch implementation. These are user-reported real-endpoint results, not agent-measured values. The new humanised job protocol is a subsequent implementation requiring a fresh real-endpoint retest; intentional pauses/corrections must not be compared against the plain throughput target.

## Humanised job protocol

`humanised_batch_v2` adds authenticated submit/status/pause routes. Jobs are acknowledged before execution, so a 30-second intentional pause cannot cause an ambiguous 3-second request timeout. One 1–64 character job is retained; sender UI accepts 2–64 (the final chunk can have one character). Speed validation is 1–800 WPM on both endpoints. Independent receiver RNG streams preserve randomized pause placement when corrected mistakes are enabled, including across batch boundaries. Timing options are immutable per session. No dependencies were added.

New recording-backend integration runs used actual loopback Paramiko SSH and the actual receiver handler. At 100 ms injected request delay / 50 ms injected channel setup, plain 100 words / 464 characters in batches of 64 completed in **10.168 s total**, first→last recording emission **9.713 s**, exact output; 8 submissions, 44 status polls, 2 SSH channels including probe. A combined random-pause / 15% mistake-rate test at 400 WPM delivered 20 words / 99 characters exactly in **7.227 s total**, including corrected mistakes and 60–100 ms pauses. These are isolated simulated-delay results, not measured Cloudflare or Quartz event-to-document equality. See `HUMANISED_BATCH_RESULTS.json` for raw data.

## Humanised batching installation and final QA

New code was installed into the existing Debian sender and Mac receiver environments after the user confirmed the connected session was ready to restart. Previous runtime files and Debian source changes were backed up under `~/.local/share/ghostkeys-backups/`. The existing Python environments, SSH configuration, receiver token, OS credential stores and Cloudflare configuration were preserved. Both GUI apps restarted successfully. An authenticated read-only capability check of the running Mac receiver confirmed `humanised_batch_v2` (receiver initially disarmed).

Final regression runs on this Mac: sender **95 tests / 91 passed / 4 skipped**; receiver **92 tests / 87 passed / 5 skipped**. Skips concern unsupported native Linux/Windows platform checks/assets. Installed Debian checks: **11 targeted sender transport/preference tests passed**, followed by **2 UI control tests passed** using the installed application modules and real Debian Tk desktop. The first UI fixture attempt imported staged modules without their VERSION asset; it was corrected to load installed modules and rerun successfully. No application-runtime failure resulted. A protocol test also exposed missing `Connection: close` on rejected persistent HTTP requests; the handler now declares closure explicitly, and affected tests pass.

Python compilation and whitespace checks passed. Added coverage includes 64-character exact output, strict bounds/options validation, fixed/random pause positions across batch boundaries, corrected mistakes combined with random pauses, per-character focus checks, interrupted long pauses, pause/resume cursor preservation, lease expiry, old-worker/new-session isolation, authentication and ownership on every new route, immutable session timing, progress acknowledgement validation, no replay after uncertain submit/status, mode persistence and Humanise read-only UI state. No new dependency was added. Live Humanised Batch typing and Cloudflare timing remain for the user's manual test; no automatic typing was initiated during this installation. No version bump, GitHub push, tag or release was made.
