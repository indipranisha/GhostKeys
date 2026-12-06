# Android receiver 2.2.0 stable promotion

Scope: receiver-android only. Promote the existing built-in restricted SSH implementation from commit a7150e5; preserve package dev.ghostkeys.receiver, version 2.2.0/code 2002000 and owner signing identity. Other platform application versions and branches are outside this receiver-specific release.

The preview already used version 2.2.0. Stable promotion keeps that semantic version; do not increment it solely to remove the preview release classification. The isolated preview remains a different package and requires manual migration to the regular APK.

Reuse successful implementation CI 47631183906: JVM tests, Lint, debug/release builds, API31/API36 six passing instrumentation tests and one opt-in physical fixture skipped per emulator. Local API35 and physical Android17 Wi-Fi authentication/restrictions checks remain applicable because runtime code/dependencies/build configuration are unchanged. The user additionally confirmed successful built-in SSH use. Verify regular signed APK upgrade over 2.1.2 and update selection against published stable metadata.

Publish annotated tag v2.2.0 as a stable GitHub release with regular receiver APK, source archive, SHA256SUMS and provenance/test evidence. Verify owner certificate, non-debuggable/minSDK31 metadata and exact non-signature CI APK contents. Validate documentation-only delta from tested source. Keep external SSH optional, never a prerequisite. Do not copy private Preview credentials or change phone keyboard/account settings automatically.

Known limits: OEM battery/background behavior, unsupported secure editors and lack of long-duration performance/battery measurements remain documented. Stable is not a claim of universal OEM certification.
