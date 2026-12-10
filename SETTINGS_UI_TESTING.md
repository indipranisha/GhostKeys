# iOS Settings presentation regression checks

The unpublished candidate fixes Help and Privacy sheets that dismissed immediately when presented from a lazy Form section. Settings now owns a single sheet destination. Returning from a child sheet preserves the unsaved connection draft. Privacy Cancel discards its local consent draft; Save applies only that choice.

Sender Settings has one **Scan receiver QR** toolbar icon; the duplicate row has been removed. Scanning uses Apple VisionKit, requires Camera permission and supported hardware, and changes only the settings draft. Save is required; password, ports and trusted host key remain unchanged. Manual entry remains available.

## Repeatable regression runner

Install this role's current simulator app, then generate a separate UI-test project without rewriting the application project:

```sh
mkdir -p /tmp/GhostKeysSettingsTests
xcodegen generate --spec settings-ui-tests.yml --project /tmp/GhostKeysSettingsTests
xcodebuild -project /tmp/GhostKeysSettingsTests/GhostKeysSenderSettingsRegression.xcodeproj -scheme GhostKeysSettingsRegression -destination 'platform=iOS Simulator,id=YOUR_SIMULATOR_UUID' -derivedDataPath /tmp/GhostKeysSettingsTestsDerived CODE_SIGN_IDENTITY=- test
```

Tests open Help/Privacy repeatedly, assert they remain open until dismissed, check unsaved settings survive child sheets and Settings Cancel, and verify Privacy Cancel preserves the saved consent. Sender also checks QR-scanner cancellation and unsaved draft preservation. Simulator camera-unavailable fallback is distinct from real optical QR scanning.

For physical tests, save any editor text first: the runner relaunches the app. Sign the disposable test target for the paired device, keep the phone unlocked, and handle Camera permission explicitly before the scanner case. Do not use production credentials for tests.

No release publication or version advancement is authorized by these checks. See the local dated test report for actual results and hardware limitations.
