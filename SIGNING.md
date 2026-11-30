# APK signing and release maintenance

The runtime APK includes its third-party dependencies. JDK/Gradle/SDK tools are build-time requirements only.

Use JDK 17 and the Android SDK to run `./gradlew testDebugUnitTest lintDebug assembleRelease`. The release APK is unsigned until the owner signs it. Never distribute the debug APK as the stable release.

The first production key was created on the owner's Mac outside the repository at `~/.local/share/ghostkeys-release/ghostkeys-release.p12`. Its password is in `signing-password` in the same owner-only directory; its public fingerprint is in `certificate-sha256.txt`. Keep a protected backup of this directory. Losing/replacing the key prevents normal upgrades of installed APKs. Neither the key nor password is embedded in the app, committed, or uploaded to CI.

The included `tools/SignApk.java` loads that persistent key and signs/verifies APK v1/v2/v3 using Google's `com.android.tools.build:apksig:8.13.0` library. With the library in `apksig.jar`:

```sh
javac -cp apksig.jar tools/SignApk.java
java -cp apksig.jar:tools SignApk app/build/outputs/apk/release/app-release-unsigned.apk GhostKeys-1.3.0-android.apk
```

On Windows, use `;` rather than `:` in the Java classpath. Signing must occur on the machine holding the owner's protected key. Public SHA256 signing-certificate digests can be shared; the private key/password cannot.

Publication uses the committed `tools/stage_release.py` and release workflow. The owner supplies a `release-payload.json` containing signed APK blob-chunk SHAs, APK digest/size, public certificate digest, exact successful source/platform workflow runs, release notes and tag target. No private signing material is sent. The workflow verifies every Git object/digest, compares the signed APK's application entries with the unsigned APK from its exact tested build, verifies the certificate with Android's apksigner, and only then publishes the versioned APK, digest and verification/dependency reports to GitHub Releases. Published releases are never silently overwritten.

For subsequent versions, advance semantic versionName and monotonic versionCode (major × 1000000 + minor × 1000 + patch), retain the same application ID and signing key, update the release workflow/version metadata, rerun verification and publish a new release. The Android updater accepts a newer compatible stable release with the expected APK name/digest and matching certificate, then requests installation through Android.
