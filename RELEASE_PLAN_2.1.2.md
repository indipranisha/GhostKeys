# GhostKeys 2.1.2 release scope

Six desktop roles are eligible for a stable release after their platform gates pass. Four mobile roles remain test candidates pending physical-device interoperability and distribution-signing acceptance. All role source versions are 2.1.2; this does not turn mobile test packages into stable products.

## Maintained branches

- [receiver-android](https://github.com/indipranisha/GhostKeys/tree/receiver-android)
- [receiver-ios](https://github.com/indipranisha/GhostKeys/tree/receiver-ios)
- [receiver-linux](https://github.com/indipranisha/GhostKeys/tree/receiver-linux)
- [receiver-macos](https://github.com/indipranisha/GhostKeys/tree/receiver-macos)
- [receiver-windows](https://github.com/indipranisha/GhostKeys/tree/receiver-windows)
- [sender-android](https://github.com/indipranisha/GhostKeys/tree/sender-android)
- [sender-ios](https://github.com/indipranisha/GhostKeys/tree/sender-ios)
- [sender-linux](https://github.com/indipranisha/GhostKeys/tree/sender-linux)
- [sender-macos](https://github.com/indipranisha/GhostKeys/tree/sender-macos)
- [sender-windows](https://github.com/indipranisha/GhostKeys/tree/sender-windows)

Historical branch tips are retained in `BRANCH_ARCHIVE.json` and corresponding annotated archive tags. Only the ten platform roles remain branches. No shared history is rewritten.

## Validation and distribution

The macOS sender updater regression checks historical local checkout names, role isolation, origin validation and read-only discovery. Run the existing desktop suites and installer checks on native CI. Android lint/build/unit and API 31/35/36 device jobs and iOS simulator gates retain their existing coverage. Reuse unchanged application results for documentation-only commits, recording the exact CI/application difference in release verification.json.

Desktop setup ZIPs include role files and launchers. Unsigned macOS .pkg files install an online setup app, requiring Git/Python/Tk and Internet. macOS package structure and contents are checked; clean-machine interactive Gatekeeper installation is unverified. Linux shell and Windows command setup require their documented OS prerequisites. There are no self-contained signed Windows executables or offline Linux packages in this release.

Android sender preview uses a separate package and persistent development signing identity. It cannot replace the original signed sender; do not uninstall the original to test it. Android receiver is development-signed. iOS ZIPs contain universal Simulator apps, not signed physical-device IPAs. Receiver relay transport is implemented; physical-phone relay/network permissions and long-session behaviour still require acceptance testing. Do not claim these mobile packages stable.

No UI redesign or protocol changes are included in this maintenance patch. Prior UI/input/security results remain applicable where source is unchanged. Physical-device battery, throughput and performance measurements are not newly claimed.
