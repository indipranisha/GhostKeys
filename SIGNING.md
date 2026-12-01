# APK signing and release maintenance

Build using JDK 17 and SDK 36: `./gradlew testDebugUnitTest lintDebug assembleRelease assembleDebug assembleDebugAndroidTest`. Runtime dependencies are bundled; Gradle/JDK/SDK are build-time tools. The `upgrade-check` module is a separate CI harness and is never part of the production APK.

The persistent production key is outside Git at `~/.local/share/ghostkeys-release/ghostkeys-release.p12`, with its password in `signing-password` in that owner-only directory. Back up the protected directory. Neither file may be uploaded to CI or committed. The public fingerprint is in `certificate-sha256.txt`. Keep the application ID and signing key unchanged for upgrades.

`tools/SignApk.java` loads that key and enables APK v1/v2/v3 signing with Google apksig 8.13.0. Verification applies the schemes required by supported API 31+ devices. Compile/run with the library in `apksig.jar`:

```sh
javac -cp apksig.jar tools/SignApk.java
java -cp apksig.jar:tools SignApk app/build/outputs/apk/release/app-release-unsigned.apk GhostKeys-2.0.1-android.apk
```

Use `;` as the classpath separator on Windows. Signing stays on the machine holding the protected key. Compare every non-signature ZIP entry against the unsigned APK from the exact successful source CI run. Validate all ABI native-library ELF/ZIP alignments for 16 KB pages and record SHA256/size/certificate.

Prepare upgrade-request.json in the **same final Android release commit** with version, candidate_tag, previous_version, previous_sha256 and the pinned production certificate. Its push starts both the source verification workflow and signed-upgrade workflow. The latter waits for the successful source run with exactly the same GITHUB_SHA and for the signed candidate asset in the private draft; no signing key enters CI.

After the source run succeeds, sign its exact unsigned release APK locally. Create a private **draft** release under candidate-VERSION, targeted at that source commit, and upload GhostKeys-VERSION-android.apk. The wait gate resolves the source run and the candidate's SHA256/size from GitHub, verifies pinned identity and source equivalence, then runs the real previous-production upgrade on API 31/35/36. The old production APK saves encrypted fixture credentials/profile/trust, and the upgraded non-debuggable app must reconnect without new credentials or trust. Runtime request fields are generated only in the disposable CI checkout, avoiding a self-referential commit hash or a post-test source commit.

Publish as vVERSION, stable/latest, only after both Python 3.11/3.13 matrices for all five desktop roles, the Android source/native matrix and signed upgrades pass. Global and role tags must point to the exact validated final commits. Attach role source archives, checksums, native evidence, inventories and signature/security reports. Never replace an already published release asset. The old blob-staging publisher is retired; authenticated Git/gh handles publishing.

Advance semantic versionName and monotonic versionCode (major × 1000000 + minor × 1000 + patch) for subsequent builds. Updates require a compatible newer stable APK, digest and matching installed certificate, followed by native installer confirmation.

Private draft downloads use the release asset ID API with authenticated binary responses. Tag-based release lookup/download is reserved for published releases; it does not reliably resolve drafts. The source gate has a bounded 30-minute wait and fails closed.
