# GhostKeys 1.3.1 — receiver-windows verification

The native role suite verifies protocol/ownership, manual arming, transfer counts, clipboard/settings, tray restore, launcher lifetime/fallback, UI geometry/contrast and updater rollback as applicable to this role. Native platform-specific skips are explicit in CI logs and are not physical input tests.

The new update-status regression confirms that a successful newer-version discovery creates the About dot, an offline retry preserves the known version/dot while displaying the error and using the retry interval, and a subsequent successful current-version check clears the dot. Worker threads must not access GUI state. Existing Git-fixture tests cover stable-tag filtering and source/installed-version preservation.

All release gates, exact source commits/trees and workflow results are recorded in the release verification.json. README and INSTALLATION.md cover installation, required permissions and known-issue resolutions. Native GUI checks and developer review are not a participant usability study, physical all-hardware certification or an unlimited soak guarantee. The application does not provide physical USB HID, firmware/UEFI or secure-desktop input.

The 1.3.0 release remains available with its original evidence; this patch preserves wire compatibility and the established 6px tabs/4px buttons.

## Completed 1.3.1 results

**PASS** — [native receiver-windows CI](https://github.com/indipranisha/GhostKeys/actions/runs/46451178464), tested commit `dca319ed8af3dd46ffb997657163d62ca5ff6867`: 64 tests discovered, 4 explicit platform/permission skips, zero failures. The offline-update-dot regression passes. Source and installed-version discovery remain read-only.

The local Mac suite also passed 64 tests with five platform/permission skips. All five desktop role CI gates and the Android API 26/35/36 matrices passed before release. Completed source and binary provenance is attached as verification.json to the stable release.
