# GhostKeys 2.1.0 — sender-windows validation

Native GitHub Windows runner checks on Python 3.11 and 3.13 passed. The final candidate [Actions run](https://github.com/indipranisha/GhostKeys/actions/runs/47539840608) passed the role suite (81 tests, 3 platform skips on Python 3.13), PowerShell script parsing, Python syntax, dependency consistency, and a click-wrapper role installation with a verified 2.1.0 launcher.

Pinned application requirements were scanned with pip-audit, which reported no known vulnerabilities at the time of the scan. A redacted gitleaks scan found no secrets in the candidate tree. These scans do not prove zero risk.

Automated checks do not replace a physical end-to-end test across two Windows machines, every keyboard layout, an enterprise policy review, or prolonged soak testing. The Windows source installer uses the current user's profile and requires an elevated PowerShell session for prerequisite setup. A signed native installer is not included. See [installation guidance](INSTALLATION.md) and the release verification manifest for exact commits and artifacts.
