# Humanised batch protocol v2

Capability: `humanised_batch_v2`. Existing Character operations remain available. Authentication, current-sender ownership and platform input permissions apply to every request. iOS receiver carries the same protocol through its existing authenticated HTTPS relay; it does not become an unrestricted system keyboard or SSH daemon.

## Sender controls

Typing preferences has **Timing / Humanise / Batch**. Batch offers **Character / Batch** selection and an integer size **2–64 source Unicode scalars**. Final chunks may contain one character. Humanise fields become read-only in Batch mode; their values are retained and applied by the receiver. Select Character to edit them, then return to Batch. Character remains the legacy per-operation path. Android Bluetooth stays locally paced and does not use receiver network batches; its saved network batch preferences remain intact.

## Submit and progress

`POST /batch_submit` includes `client_id`, `session`, zero-based scalar `index`, `text` (1–64 supported scalars), Boolean `final`, and `options`:

```json
{"wpm":100,"frequency":40,"pause_min":1000,"pause_max":2000,"random_pauses":true,"mistakes":true,"mistake_rate":2}
```

WPM is finite 1–800. Frequency is integer 0–10000 (0 disables pauses). Pause bounds are whole milliseconds 0–30000, Min ≤ Max; mistake rate is integer 0–100. Timing is immutable within a session. Each receiver accepts one job at a time and enforces the exact next source cursor. Duplicate/out-of-order submissions are rejected, never replayed.

Submission returns immediately with `id`, `index`, `applied`, `next_index`, `state`, `complete`, `paused`, and `transfer`. States: `running`, `done`, `error`, `cancelled`. `applied` counts only completed intended characters, excluding wrong letters and backspaces. `complete` is true only for `done`; `next_index = index + applied`. `transfer` contains acknowledged intended words/characters/UTF-8 bytes, not SSH/network overhead.

`POST /batch_status` with session and job id reports a monotonic acknowledged prefix. `POST /batch_control` with session and Boolean `paused` changes pause state. The receiver owns pacing, randomized pauses and corrected mistakes, including pauses crossing job boundaries. The sender polls progress independently of character emission. Slow network responses do not add a round trip after every character, although gaps between jobs and delivery of controls still depend on network latency.

Stop, Disarm, Disconnect, focus changes, token rotation, receiver shutdown or an expired sender lease cancel pending input. Source settings and authentication are not erased by mode switches. Platform input operations already in flight may finish; correction/focus failures can leave an unacknowledged partial correction. Inspect destination text before restarting after any ambiguous acknowledgement. Neither submit nor input requests are automatically replayed. No new job is queued until the previous job is completed and acknowledged.

## Scope and validation

Desktop receivers preserve their existing Quartz, Windows or X11 backend. Android requires its selected IME and focused supported field. iOS requires its selected keyboard extension, Full Access, a configured private relay and a supported field; secure/system surfaces remain subject to iOS restrictions. iOS Sender and Receiver 2.5.1 are **hardware-tested for the scoped physical exact-text workflows**, including Receiver Batch pause/resume and correction. See [current evidence and limits](IOS_HARDWARE_VALIDATION_2.5.1.md). Compile checks alone are not runtime validation. See [iOS hardware testing status](IOS_HARDWARE_TESTING.md).

The previous plain batching user benchmark passed at 8.62 s LAN / 19 s Cloudflare for 100 words / 464 characters with exact output. Those values are not new measurements for every platform or for humanisation enabled. Intentional pauses/corrections increase duration. No Cloudflare configuration was modified for this feature. Runtime versions and latest stable release are unchanged in this branch update.
