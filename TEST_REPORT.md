# CLI validation report

Candidate: **2.5.1+cli.1**. Date: 11 December 2026. These new CLI branches are development builds, not a new stable release. Existing GUI release assets and ten GUI branches are unchanged.

## Executed locally on macOS / Python 3.13.18

| Check | Result and boundary |
| --- | --- |
| Sender unit/regression suite | 32 tests passed |
| Receiver unit/regression suite | 43 discovered: 41 passed, 2 skipped because they require Windows/Linux |
| Real SSH pair with recording backend | Exact 35-character Character send; exact 174-character Batch/Humanise send at size 128; pause/resume, Stop, refusal of wrong host identity before password auth, and restricted forwarding failure passed |
| Native macOS typing | Actual Quartz events into a disposable native NSTextView: Character 42 characters exact; Batch 68 cumulative exact, including Unicode, repeated spaces and Return. Real restricted loopback SSH and token authentication; guarded to the target PID |
| Interactive terminal smoke | Sender load/count/select/clear/undo/redo/settings cancel/profiles/quit and Receiver Arm/Disarm/status/token rotation/quit passed in real PTYs; Receiver smoke used explicit dry run |
| Packaging | Both roles installed together in a fresh environment; pip check passed; universal wheel builds and a clean wheel-only import/offline-help smoke passed. OS/native dependencies are selected by package markers, not bundled as standalone executables |
| Installer | Both installers' dry-run plans passed; Python syntax checked. No user-wide CLI install or SSH-service/permission change was performed |
| Security regressions | Authenticated protocol owner/session enforcement, focus and disarm guards, no uncertain replay, token revocation/rotation atomicity, protected/nonsecret profile separation, endpoint-bound secrets, write-failure rollback, backend-error redaction, dirty-update refusal and safe offline checks passed |

See [local checks](validation/local.json), [real SSH recording results](validation/pair.json) and [native Mac text hashes](validation/native-macos.json). The native Mac result remains applicable after subsequent CLI metadata/help/error-redaction refinements: input emission, focus binding and pacing logic were unchanged. No battery, CPU/RAM/long-soak or production network throughput claim follows from these short tests.

## Reproduce

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python install.py --dry-run
python -m pip wheel --no-deps --wheel-dir dist .
```

From a Sender checkout with a Receiver checkout/dependencies also available:

```sh
python tools/validate_pair.py --receiver-source ../GhostKeys-CLI-receiver --report pair-results.json
```

The default pair test uses real local SSH but a **recording input backend**, never real OS keystrokes. Optional `tools/validate_macos.py --receiver-source ... --report native-results.json` requires macOS, Xcode command-line tools and Accessibility permission. It creates its own disposable native target and refuses input outside its PID; it is not a test to run against a private document. Receiver's optional `tools/validate_x11.py` is restricted to explicitly opted-in Xvfb and checks native key event order, not physical hardware or saved document text.

## Cross-platform CI

The CLI workflow covers Windows, Ubuntu Linux and macOS on Python 3.11 and 3.13, with wheel artifacts. Sender adds the real-SSH/recording pair test against `cli-receiver`. Receiver adds an isolated native X11/Xvfb input-event check. At this initial documentation snapshot these jobs are configured but not yet executed; verified run links/results will be appended after publishing the branches. Do not infer a pass from workflow configuration.

## Remaining limits

Native Windows target-text typing, physical Linux desktop/application behavior, additional OS/architecture/desktop combinations, actual QR-camera capture (not implemented), live OS clipboard behavior on each platform, OS keyring unlock/denial paths, external-network interruption/long soak and resource/performance acceptance are not certified. Windows ABI and Linux session-guard checks are native CI checks, not full hardware validation. Linux Receiver supports **X11 only**, not Wayland or a displayless system; macOS Accessibility and Windows privilege/security restrictions remain. See [KNOWN_ISSUES.md](KNOWN_ISSUES.md) and [installation permissions](HOW_TO_INSTALL.md).

Temporary test SSH servers, receiver instances and disposable native target were closed; their credentials are ephemeral. Normal Receivers never record target text. The native test used per-app volatile punctuation settings and did not change global macOS typing preferences. No user credentials, receiver tokens, QR secrets, private keys or real target text are published in these reports.
