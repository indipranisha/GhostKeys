# Command reference

All configuration values use `key=value`. Run `help --all` for the complete bundled offline guide, or `help` / `--help` for the role's exact arguments. Shell commands are parsed with shlex; there is no shell-command execution/eval. Quote paths containing spaces. Connection metadata/acknowledgement summaries are JSON; diagnostics go to stderr. Tokens/passwords are never accepted as plain command-line arguments.

## Sender

`ghostkeys-sender` (or `shell`) opens the terminal console. `Ctrl+C` requests Stop; `quit`/EOF stops and disconnects. During a send, the console remains responsive.

| Command | Purpose |
| --- | --- |
| `configure host=... username=... ssh_port=22 receiver_port=8765 --alias office` | Validate and save a named destination; no connection is made |
| `configure --remember` | Explicitly save prompted/current credentials in approved OS secure storage |
| `profiles list`, `profiles use office`, `profiles show office`, `profiles forget office`, `profiles delete office` | Aliases, nonsecret settings and protected-secret lifecycle; disconnect before switching |
| `connect`, `disconnect`, `status` | Persistent shell session and actual peer health |
| `arm`, `disarm` | Authenticated Receiver control; color/UI switches are replaced with acknowledged status |
| `load file.txt`, `paste`, `show`, `show --progress`, `stats` | UTF-8 editor, optional green acknowledged prefix, live counts |
| `select START END`, `select-all`, `copy`, `cut`, `paste`, `undo`, `redo`, `clear` | Unicode-code-point selection and editing; no selection means copy/cut the whole editor; paste appends unless a selection is active |
| `set wpm=100 countdown=3000` | Change draft timing; `save` persists it; `cancel` discards drafts while disconnected |
| `set frequency=40 pause_min=1000 pause_max=2000 random_pauses=on` | Random character intervals vs every N characters; interval 0 disables pauses |
| `set mistakes=on mistake_rate=2` | Introduce wrong ASCII letters, Backspace, correct letter |
| `set typing_mode=batch batch_size=16` | Receiver-paced batches, 2–128 characters; `typing_mode=char` selects legacy Character mode |
| `send`, `send --arm`, `pause`, `resume`, `stop` | Start/resume the current snapshot; remote arming is explicit with `--arm` |
| `send --restart` | Explicit whole-editor restart after stopping/uncertain output; inspect the target first |
| `import-pairing file.json` | Import IPv4/username/token into process draft; SSH password/key and ports stay unchanged |
| `save`, then optionally `configure --remember` | Save pairing endpoint metadata; explicitly persist its token only in secure storage |
| `about`, `doctor`, `help GK-TOKEN-1005`, `update --check`, `update` | Identity, prerequisites, organized coded troubleshooting and guarded branch updates |

Timing is validated as WPM 1–800; countdown/pause milliseconds 0–30000; frequency 0–10000; mistake rate 0–100; Min ≤ Max. Batch/Humanise are command settings rather than exclusive screen tabs: configured pauses/mistakes remain active in Batch mode.

For scripting, there is no persistent connection between independent processes. Use `send --file file.txt`, `send --stdin` or `send --clipboard`; these connect, send and disconnect. `--arm` requests arming explicitly. Exit 0 means verified completion; 1 indicates an error/stopped send, 2 an argument error, and 130 interruption. No extra keystrokes are sent on exit. Final acknowledged counts remain available in the JSON summary after disconnect. A one-shot `status` reports this process's disconnected state; use the shell for live status.

Set `GHOSTKEYS_TOKEN_FILE` to a private token file or `GHOSTKEYS_TOKEN` in the process environment; use `GHOSTKEYS_SSH_PASSWORD` if not using an SSH key/agent. Environment variables can be visible to the same user/administrators; prefer prompts or an OS keyring interactively and a private automation environment. Never put secrets in shell history. `--host-fingerprint SHA256:...` is a verified trust pin for a previously unknown host; it never overrides a changed known key. `local_port=0` selects an available loopback tunnel port. Long countdowns/pauses keep the application lease alive with heartbeats.

Counters: Words, Characters, Spaces and punctuation-ended Sentences describe the editor. Transfer bytes/characters/words and B/s, char/s, words/s, char/min, words/min describe Receiver-acknowledged intended text, excluding SSH/HTTP overhead and correction keystrokes. They do not prove a target application saved its document; verify the destination.

## Receiver

`ghostkeys-receiver run` opens a live local management console. It binds loopback only and starts disarmed. `Ctrl+C`, `quit` or EOF shuts it down and disarms. Global Escape also disarms when the native backend can observe it. `run --headless` disables the console, not the need for a logged-in desktop; the authenticated Sender can arm/control it.

| Command | Purpose |
| --- | --- |
| `configure receiver_port=8765 ssh_port=22 username=... --alias office` | Save role-local pairing/listener metadata while stopped; this does not create/change an OS SSH account |
| `profiles list`, `profiles show`, `profiles use office`, `profiles delete office` | Named metadata and per-profile Receiver tokens; quit before changing active profile/listener settings |
| `token show`, `token copy`, `token rotate` | Explicit disclosure/copy or atomic replacement; live shell rotation invalidates previous clients without silently disarming |
| `pairing --ip 192.0.2.10 --username user --output pairing.json` | Private compatible pairing JSON; protect/share it as a credential |
| `pairing --ip 192.0.2.10 --qr`, `pairing --ip 192.0.2.10 --qr --output pairing.png` | Terminal QR or PNG; token is intentionally visible to the scanner |
| `arm`, `disarm`, `status` | Local controls and peer OS/architecture/version plus connection/transfer details |
| `stop` | End active typing while retaining arming; `disarm` also changes arming |
| `disconnect` | Revoke the current owner/session while retaining arming |
| `doctor`, `about`, `help CODE`, `update --check` | Input readiness, product info and coded diagnosis |
| `update` | Only while the Receiver is stopped; no dirty-source overwrite |

`run --port N` temporarily overrides the listener. `--port 0` selects an available test port. Offline token rotation is blocked while a Receiver owns the configuration lock; use the live shell or stop it. `run --dry-run --record-file private-test.txt` is an explicit recording fixture, **not actual typing**. It never emits OS keys; recorded contents are sensitive and require explicit opt-in. Normal receivers never log target text. For production, omit both flags.
