# CLI validation report — 2.6.0

13 December 2026. Local Sender suite: **33 passed**. Local Receiver suite: **43 discovered, 41 passed, 2 OS-specific skips**. Both wheels built; installer dry-run and combined fresh-environment dependency installation passed. The real restricted-SSH/recording test preserved 35 Character and 174 Batch/Humanise characters exactly, exercised pause/resume and Stop, rejected the wrong host key before password authentication, and failed closed on refused forwarding. The recording fixture emits no native keys.

The dependency advisory audit found no known vulnerabilities in 51 third-party distributions. The two GhostKeys distributions are not listed on PyPI and have no advisory lookup coverage; their source is covered by the tests and changed-source checks. This is a point-in-time advisory check, not proof that all vulnerabilities are absent. Current hosted verification: [run 49090062145](https://github.com/indipranisha/GhostKeys/actions/runs/49090062145). Final conclusions, exact source commits and hashes are in the coordinated release's CI_VERIFICATION.json and EXECUTION_REPORT.md. Native Windows application text and physical Linux desktop behavior remain unverified; Linux Receiver requires X11.

The earlier macOS native exact-output and Xvfb key-event results below remain applicable to the unchanged emission/focus/pacing logic. They were **not re-executed as physical tests of 2.6.0**. No new long-soak, resource, external-network or Cloudflare benchmark is claimed. CLI settings are isolated from GUI settings.

## Historical CLI candidate evidence (retained with original version and dates)

# CLI validation report

Candidate: **2.5.1+cli.1**. Local validation: 11 December 2026; CI/report update: 12 December 2026. These new CLI branches are development builds, not a new stable release. Existing GUI release assets and ten GUI branches are unchanged.

## Executed locally on macOS / Python 3.13.18

| Check | Result and boundary |
| --- | --- |
| Sender unit/regression suite | 33 tests passed |
| Receiver unit/regression suite | 43 discovered: 41 passed, 2 skipped because they require Windows/Linux |
| Real SSH pair with recording backend | Exact 35-character Character send; exact 174-character Batch/Humanise send at size 128; pause/resume, Stop, refusal of wrong host identity before password auth, and restricted forwarding failure passed |
| Native macOS typing | Actual Quartz events into a disposable native NSTextView: Character 42 characters exact; Batch 68 cumulative exact, including Unicode, repeated spaces and Return. Real restricted loopback SSH and token authentication; guarded to the target PID |
| Interactive terminal smoke | Sender load/count/select/clear/undo/redo/settings cancel/profiles/quit and Receiver Arm/Disarm/status/token rotation/quit passed in real PTYs; Receiver smoke used explicit dry run |
| Packaging | Both roles installed together in a fresh environment; pip check passed; universal wheel builds and a clean wheel-only import/offline-help smoke passed. OS/native dependencies are selected by package markers, not bundled as standalone executables |
| Installer | Both installers' dry-run plans passed; Python syntax checked. No user-wide CLI install or SSH-service/permission change was performed |
| Security regressions | Authenticated protocol owner/session enforcement, focus and disarm guards, no uncertain replay, token revocation/rotation atomicity, protected/nonsecret profile separation, endpoint-bound secrets, write-failure rollback, backend-error redaction, dirty-update refusal and safe offline checks passed |

The Sender editor acknowledgement highlight was also fixed to reset after an edit, with a dedicated regression test.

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

The complete hosted matrices passed on 12 December 2026 (Asia/Kolkata):

| Role | Tested source commit | Verified run | Result |
| --- | --- | --- | --- |
| Sender | `b91fc453d3287c3c4f8bbe45776eb4d96e7546a3` | [48851449780](https://github.com/indipranisha/GhostKeys/actions/runs/48851449780) | All 7 jobs passed: Windows, Ubuntu and Intel macOS × Python 3.11/3.13; real-SSH recording pair |
| Receiver | `04fae260ad3fa6a0a5c50c908c3b9f2fc0618f7b` | [48847719170](https://github.com/indipranisha/GhostKeys/actions/runs/48847719170) | All 7 jobs passed: Windows, Ubuntu and ARM macOS × Python 3.11/3.13; native X11/Xvfb |

Each matrix checks dependency installation/`pip check`, unit/regression tests, CLI launch, installer dry-run and wheel build. Platform-specific tests skip only on other operating systems. Receiver Windows ABI checks and Linux Wayland rejection passed on their respective native CI runners. The isolated Linux native input test received exact key-down/up events for `a`, Space, Return and Backspace; this is not a physical desktop/application-text certification.

The first Sender Mac ARM 3.11 attempt could not acquire a runner; GitHub explicitly reported hosted ARM capacity constraints, with no code steps executed. A superseded queued run was cancelled, and the final matrix used the [supported Intel runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners); all tests were retained and passed. Non-failing Actions Node-runtime deprecation warnings remain; GitHub ran those actions under Node 24 successfully.

See [CI job evidence](validation/ci.json), [CI recording pair](validation/pair-ci.json), [native Xvfb evidence](validation/native-linux-xvfb.json) and [verified wheel hashes](validation/packages.json). Both public Git branch packages installed successfully; the latest CI wheels also passed a clean import/version/bundled-help smoke. Wheels require their normal OS-selected dependencies and are not standalone executables. Final evidence/documentation commits change no tested runtime code, dependency configuration or workflow.

## Remaining limits

Native Windows target-text typing, physical Linux desktop/application behavior, additional OS/architecture/desktop combinations, actual QR-camera capture (not implemented), live OS clipboard behavior on each platform, OS keyring unlock/denial paths, external-network interruption/long soak and resource/performance acceptance are not certified. Windows ABI and Linux session-guard checks are native CI checks, not full hardware validation. Linux Receiver supports **X11 only**, not Wayland or a displayless system; macOS Accessibility and Windows privilege/security restrictions remain. See [KNOWN_ISSUES.md](KNOWN_ISSUES.md) and [installation permissions](HOW_TO_INSTALL.md).

Temporary test SSH servers, receiver instances and disposable native target were closed; their credentials are ephemeral. Normal Receivers never record target text. The native test used per-app volatile punctuation settings and did not change global macOS typing preferences. No user credentials, receiver tokens, QR secrets, private keys or real target text are published in these reports.
