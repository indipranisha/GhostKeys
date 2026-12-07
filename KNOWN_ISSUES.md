# Known issues

See [test results](TEST_REPORT.md) for measured coverage, skips and remaining checks. Network mode requires a reachable SSH service; hotspot client isolation can prevent connections. macOS requires Accessibility permission; Linux input requires X11. Tokens must remain private.

Source installers are not signed native packages. Physical cross-machine acceptance remains limited to documented evidence.

## Updates blocked by local checkout changes (fixed in 2.3.1)

The 2.3.1 updater downloads the official role branch into a detached snapshot and preserves tracked edits, untracked files, branches and commits in the original checkout. Installed code comes from that official snapshot; local source customizations remain available for review in your checkout. Updates never reset, stash or merge your work. GitHub downloads are public and require no personal access token.

If the currently installed, older updater still refuses to proceed, download and run the latest role installer from the 2.3.1 release. Linux/macOS click installers create a new source cache and leave existing source folders untouched. Your saved app settings and credential store are retained.
