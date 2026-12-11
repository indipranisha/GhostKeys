# Contributing to GhostKeys CLI

Use Python 3.11+ and a private virtual environment. Install this role with `python -m pip install -e .`, then run `python -m unittest discover -s tests -v`. Sender pair testing also requires a CLI Receiver checkout and its dependencies; see TEST_REPORT.md. Never use an ordinary application or private document as an input target. Use the recording backend unless a disposable native target is explicitly focused. Keep credentials, tokens, pairing QR files, user settings and real typed text out of commits.

The CLI roles share the existing GhostKeys protocol. Preserve authentication, focus guards, ordered acknowledgements, cooperative cancellation and no replay after an ambiguous acknowledgement. Changes to common helpers should be ported to both CLI branches. Keep validation claims tied to the actual OS/test backend. Report security issues privately as described in SECURITY.md.
