# GhostKeys macOS Sender 2.1.0 candidate — local checks

The new macOS sender role was adapted from the existing desktop sender transport and UI. It installs separately from the macOS receiver, uses the same SSH token and host-key verification protocol, and stores remembered secrets through the OS keyring. The final complete local macOS Python 3.13 test run passed 84 tests with 3 platform skips; a focused run after adding the Network/Receiver ovals passed 35 tests; the latest status/icon refinement passed 26 focused tests. These are automated tests, not live SSH typing against a physical receiver.

The initial test environment had Paramiko 4.0.0. The role installer subsequently completed in a separate sender directory with Paramiko 5.1.0 and created `/Applications/GhostKeys Sender.app`; the installed `mac_sender.py` matched the checkout. A sender process launched, but the Mac was locked during visual inspection. Live Mac-to-receiver typing, Keychain use, menu-bar restore and update from a published `sender-macos` role branch remain to be validated before stable release. macOS Sender has not been signed or notarized.

The local test does not certify Windows/Linux behavior or the new iOS/Android receiver roles. Consult the shared release plan and `RELEASE_WORKFLOW.md` for the remaining gates. No stable release is claimed by this report.
