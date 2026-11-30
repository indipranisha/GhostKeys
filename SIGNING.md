# APK signing and release maintenance

Build using JDK 17 and SDK 36: `./gradlew testDebugUnitTest lintDebug assembleRelease assembleDebug assembleDebugAndroidTest`. Runtime dependencies are bundled; Gradle/JDK/SDK are build-time tools. The `upgrade-check` module is a separate CI harness and is never part of the production APK.

The persistent production key is outside Git at `~/.local/share/ghostkeys-release/ghostkeys-release.p12`, with its password in `signing-password` in that owner-only directory. Back up the protected directory. Neither file may be uploaded to CI or committed. The public fingerprint is in `certificate-sha256.txt`. Keep the application ID and signing key unchanged for upgrades.

`tools/SignApk.java` loads that key and enables APK v1/v2/v3 signing with Google apksig 8.13.0. Verification applies the schemes required by supported API 26+ devices. Compile/run with the library in `apksig.jar`:

```sh
javac -cp apksig.jar tools/SignApk.java
java -cp apksig.jar:tools SignApk app/build/outputs/apk/release/app-release-unsigned.apk GhostKeys-1.3.1-android.apk
```

Use `;` as the classpath separator on Windows. Signing stays on the machine holding the protected key. Compare every non-signature ZIP entry against the unsigned APK from the exact successful source CI run. Validate all ABI native-library ELF/ZIP alignments for 16 KB pages and record SHA256/size/certificate.

Create a private **draft** GitHub release under `candidate-VERSION` and upload the verified signed candidate. This non-stable tag must not trigger desktop update dots. `upgrade-request.json` specifies version, candidate_tag, previous_version, both APK SHA256 values, production certificate fingerprint, source_commit and source_run_id. Pushing that file triggers `.github/workflows/signed-upgrade.yml`. It verifies the candidate against the tested unsigned build, verifies both signatures, and runs the isolated upgrade harness on API 26/35/36. The old production APK saves an encrypted fixture profile and trusted host; after an actual signed package upgrade the new production APK must reconnect without new credentials or a trust prompt. No real desktop input is emitted.

Rename the draft tag to `vVERSION` and publish it as stable/latest only after all six role CI gates and the signed-upgrade matrix pass. Attach role source archives, SHA256SUMS, native test evidence, dependency inventory and signature verification. Record exact tested runtime commits and any documentation-only archive follow-ups in verification.json. Never replace assets of an already published release. The old 1.3.0 blob-staging publisher has been retired; authenticated Git/gh now handles branch/release publishing directly.

Advance semantic versionName and monotonic versionCode (major × 1000000 + minor × 1000 + patch) for subsequent builds. Updates require a compatible newer stable APK, digest and matching installed certificate, followed by native installer confirmation.
