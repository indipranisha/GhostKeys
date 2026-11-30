# GhostKeys 1.3.1 — Android verification

The release verification.json pins the tested Android source, build artifact, all six native role gates and the signed-upgrade matrix. The production APK must match the tested unsigned build's application entries and the persistent production certificate.

## Acceptance coverage

- Five JVM tests: exact spaces/newlines, Unicode counts, independent random pauses/mistakes, cursor-safe pause/resume, no replay after uncertain ACKs, timing/port and stable-version validation.
- Native UI: launch/clipboard/counts, single About/Settings flows, Save/Cancel, memory-only choice after reopening, encrypted Keystore round trip and packaged Ed25519 support.
- Preference regressions: valid typing preferences persist independently; legacy memory-only profiles never opt into remembering; unreadable encrypted credentials do not erase ordinary connection settings.
- Native updater: real local HTTP discovery/auth headers, stable/compatible release filtering, rejection of corrupt/truncated/wrong-package/wrong-version/wrong-certificate APKs, temporary-file cleanup, valid package staging and the actual Android Install/Cancel confirmation. The test cancels installation rather than silently installing.
- Real OpenSSH password/encrypted-key authentication, fingerprint approval, trusted reconnect, changed-key rejection and the real Linux receiver protocol with an isolated recording backend. Exact corrected-letter/Backspace/Space/Return/emoji operations are checked. Receiver protocol implementations match on all three desktop OS branches; their input backends have separate native suites.
- Separate production upgrade: install signed 1.3.0, save an encrypted fixture profile and trusted SSH host, upgrade with Android's package manager to the signed candidate, and reconnect without re-entering credentials or re-trusting. This verifies the real non-debuggable APKs without exposing production app data through debug access.

Native matrices use API 26, 35 and 36. Screenshots and runner results are retained as CI artifacts. Physical Android devices, every vendor policy, live owner GitHub tokens and an unlimited soak are not claimed as tested. The local update fixtures use no owner credentials. Typing pauses on background/lock; unsent text remains memory-only; uncertain input is not replayed. End-user installation/updating still requires OS confirmation and documented receiver SSH/input permissions.

## Completed 1.3.1 results

**PASS** — [build, lint, JVM and native tests](https://github.com/indipranisha/GhostKeys/actions/runs/46451178942): five JVM tests, zero lint errors, and eight native acceptance tests on each of API 26/35/36. Nonfatal lint warnings remain recorded in the build report.

**PASS** — [real signed upgrades](https://github.com/indipranisha/GhostKeys/actions/runs/46483619113): one production 1.3.0 → 1.3.1 upgrade test on each API level. Both APK signatures/digests and candidate/source equivalence were verified. The non-debuggable production apps saved an encrypted profile, trusted the fixture SSH host, upgraded using Android's package manager, then reconnected without credential re-entry or another trust prompt. No receiver input was emitted. The separate native updater test displayed the real Install/Cancel confirmation and cancelled it safely.

Sender, Settings, About, installer-confirmation and post-upgrade screenshots were reviewed. Memory-only preference migration, automatic typing-preference persistence, credential-recovery behavior, HTTP/auth/release filtering and corrupt/wrong-identity APK rejection all pass. Physical phones, all OEM policies, a live owner's private GitHub token and indefinite soak testing remain outside this matrix.
