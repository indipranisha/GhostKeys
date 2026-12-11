# GhostKeys 2.1.0 — receiver-windows validation

**Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

Native GitHub Windows runner checks on Python 3.11 and 3.13 passed. The final candidate [Actions run](https://github.com/indipranisha/GhostKeys/actions/runs/47540634032) passed the role suite (71 tests, 4 platform skips on Python 3.13), PowerShell script parsing, Python syntax, dependency consistency, and a click-wrapper role installation with a verified 2.1.0 launcher. The receiver suite also passed an isolated native Windows keyboard-input test covering repeated spaces, Return, Backspace and focused-window checks.

Pinned application requirements were scanned with pip-audit, which reported no known vulnerabilities at the time of the scan. A redacted gitleaks scan found no secrets in the candidate tree. These scans do not prove zero risk.

Automated checks do not replace a physical end-to-end test across two Windows machines, every keyboard layout, an enterprise policy review, or prolonged soak testing. The Windows source installer uses the current user's profile and requires an elevated PowerShell session for prerequisite setup. A signed native installer is not included. See [installation guidance](INSTALLATION.md) and the release verification manifest for exact commits and artifacts.

## 2.3.1 targeted validation

Desktop role snapshot/updater and IP tests passed locally. Receiver roles additionally passed protocol, pairing and preference regressions (35 cases per receiver role); sender desktop roles passed 13 targeted updater/IP cases. Linux/macOS bootstrap tests use a fake public clone to verify pre-existing edited checkouts remain untouched. Native Windows and Linux GUI/installer checks are delegated to branch CI and are not claimed as local physical-device tests.

## 2.4.0 standardization validation

Portable UI/metrics/updater/transport checks passed locally on macOS. Full native Linux/Windows coverage is delegated to the matching CI runner.

Current README/installation/index links, role manifests, version metadata and shell/Python syntax were checked. Source-only secret scanning passed. Final CI, source commits and package digests are attached to the 2.4.0 release. No general public iOS installation or signed/notarized offline desktop package is claimed. Full battery/performance/accessibility and fresh all-platform hardware matrices were not run for this UI/documentation pass.

Native Windows 3.11 exposed an intermittent 12ms minimum-gap assertion on 800-WPM legacy batches. Batch-local deadlines and worker elapsed timing now use perf_counter, as do emission measurements; heartbeat/lease clocks remain unchanged. The original pacing thresholds remain enforced.
