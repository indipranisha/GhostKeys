# GhostKeys 2.1.0 — receiver-macos validation

**Current 2.5.1 status (11 December 2026): iOS Sender and Receiver are hardware-tested for the documented exact-text workflows.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.

Release candidate checks on 5 December 2026 used macOS runner, Python 3.11 and 3.13. The native role suite passed 73 tests, 5 skips; see [GitHub Actions run](https://github.com/indipranisha/GhostKeys/actions/runs/47515902156) for both matrix jobs, exact skips and artifacts. Syntax, dependency and installer script checks passed. Local Python 3.13 suite also passed. The installed 2.1.0 receiver opened on the Mac; its token was masked and status controls rendered. Physical keystroke injection and tray restoration were not exercised in this run.

Pinned Python application dependencies were scanned with pip-audit, with no known vulnerabilities reported at the time of the scan. A redacted gitleaks scan found no secrets in the candidate role tree. These scans cannot prove the absence of vulnerabilities or secrets.

Automated checks cover protocol handling, settings, update safeguards, GUI state and launcher behavior relevant to this role. They do not certify every display, peripheral, operating system revision or physical input surface. Network mode requires SSH and a running user-session receiver; it is not a USB or Bluetooth HID device. Linux receiver input requires X11. The macOS applications are source-installed launchers and are not signed or notarized.

The stable release's verification manifest records the exact published commits, checksums and any final limits.

## 2.3.1 targeted validation

Desktop role snapshot/updater and IP tests passed locally. Receiver roles additionally passed protocol, pairing and preference regressions (35 cases per receiver role); sender desktop roles passed 13 targeted updater/IP cases. Linux/macOS bootstrap tests use a fake public clone to verify pre-existing edited checkouts remain untouched. Native Windows and Linux GUI/installer checks are delegated to branch CI and are not claimed as local physical-device tests.

## 2.4.0 standardization validation

Full native Mac suite: 102 tests, 5 platform skips; compact receiver geometry and all new metrics/clipboard tests passed.

Current README/installation/index links, role manifests, version metadata and shell/Python syntax were checked. Source-only secret scanning passed. Final CI, source commits and package digests are attached to the 2.4.0 release. No general public iOS installation or signed/notarized offline desktop package is claimed. Full battery/performance/accessibility and fresh all-platform hardware matrices were not run for this UI/documentation pass.

Native Windows 3.11 exposed an intermittent 12ms minimum-gap assertion on 800-WPM legacy batches. Batch-local deadlines and worker elapsed timing now use perf_counter, as do emission measurements; heartbeat/lease clocks remain unchanged. The original pacing thresholds remain enforced.
