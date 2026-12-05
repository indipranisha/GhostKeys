# GhostKeys Android Sender redesign — local implementation and QA

## 5 December 2026 local icon refinement

The Network connected/disconnected glyphs were replaced with native Android vector paths from the same pinned Lucide plug/unplug artwork used by the Mac receiver. No connection state, handler or color logic changed. Offline `testDebugUnitTest`, `compileDebugAndroidTestKotlin`, `lintDebug` and `assembleRelease` completed successfully. The Android 16-only local test APK at `/Users/prateekdubey/Downloads/GhostKeys-Android16-UI-test.apk` was signed with the existing GhostKeys release certificate and passed APK signature verification. No device was connected for an on-phone visual or functional check of this refinement.

For the planned full-platform release, the candidate minimum was restored from API 36 to API 31. Offline JVM tests, instrumentation-test compilation, lint and release assembly passed. The signed local candidate at `/Users/prateekdubey/Downloads/GhostKeys-Android12-2.1.0-candidate.apk` reports minSdk 31 and the existing signing certificate. Android 12 device/emulator behavior after this change is not yet verified.

Date: 1 December 2026. Base: `sender-android` at `429b249fc911e06b5071d48500bb54b3baf94bec`. This report records the local pre-release redesign verification. The published 2.0.0 APK was its baseline. The persistent working copy is `/Users/prateekdubey/Documents/ChatGPT/GhostKeys-Android-Sender`; its companion evidence bundle is [GhostKeys-Android-Sender-Redesign-QA](/Users/prateekdubey/Documents/ChatGPT/GhostKeys-Android-Sender-Redesign-QA/INDEX.md). The local QA phase used version `2.0.0` / code `2000000`. The subsequent owner-authorized release advances Android to `2.0.1` / `2000001`; this historical local evidence must be supplemented by the exact-commit CI and signed-upgrade checks.

## 1. Executive summary

Implemented the requested Sender / Compose and Send redesign in native Material 3 Compose, added the owner-supplied developer LinkedIn link to About, and raised the supported floor to Android 12 / API 31. Existing architecture, communication and security controls are retained. Final execution evidence is recorded below; limitations are explicit.

## 2. Implemented UI/UX improvements

- Sender page uses `#F0F4F3`, white cards, 0.5dp `#E0E0E0` borders, 14dp card corners/padding and 10dp gaps.
- Two equal-width connection chips show SSH and Receiver labels plus dynamic status captions and accessible full descriptions. The four equal-width icon-over-label actions retain their original event handlers and state predicates.
- Cut, Copy, Paste | Select all, Undo | Clear are icon-only native outline assets. Each has a 48dp touch target and a content description. The toolbar and editor share one clipped 8dp outer outline without a doubled seam border.
- Live word and Unicode code-point character counts sit inside the component's bottom-right footer, outside the editable/live-highlight viewport. Counting is cached by text value.
- WPM/countdown are compact equal-width numeric fields. Typing preferences use rounded Timing/Humanise view segments. Both groups of underlying settings still apply together; defaults, saved values, validation and numeric incomplete edits are preserved.
- Header actions wrap with available width, content scrolls with safe-area/IME padding, and readable width is capped at 840dp. Status and navigation controls contrast with the light background.
- About retains its content and gains the accessible “Developer on LinkedIn” action. Its body scrolls and actions wrap when fonts or available space require it.

## 3. Design and engineering decisions

No Figma workflow or runtime library was needed. Existing Compose/state/receiver components were reused. The existing application is light-themed; OS night mode does not introduce a new, partially implemented dark theme.

Small accessibility adjustments to the visual reference: white 10–12sp labels use `#148476` (4.57:1 against white), while exact brand teal `#1A9E8F` remains the accent; requested brand teal with white would be approximately 3.32:1. Counter text is `#767676` (4.54:1 on white); unavailable/secondary labels are darkened. Disabled icons retain approximately 50% opacity and captions stay readable. Connection buttons have at least 64dp height and 48dp width on the tested narrow phone. Labels can ellipsize at narrow widths/large font scales while semantics retain their full names.

At narrow editor widths below 304dp, toolbar groups wrap into two rows to retain 48dp targets. The count gets its own footer row so entered content cannot overlap it. Timing and Humanise are mutually exclusive views, not exclusive behaviours.

Raising minSdk changed AGP's default DEX compression and initially inflated APK downloads. Explicit `dex.useLegacyPackaging=true` ([AGP reference](https://developer.android.com/reference/tools/gradle-api/8.12/com/android/build/api/variant/DexPackagingOptions)) retains the previous compressed packaging; native library packaging is unchanged. Four native libraries are byte-identical to the validated release baseline, and the new APK passes 16KB ZIP alignment validation.

The supplied LinkedIn URL is `https://www.linkedin.com/in/progressiveprateek/`. It is owner-confirmed, not inferred. The app uses ACTION_VIEW, CATEGORY_BROWSABLE and HTTPS without credential extras, and handles missing/blocked browser handlers. LinkedIn blocked automated page retrieval (HTTP 999), so independent verification of profile-page content is not claimed.

## 4. Modified files

- UI: `MainActivity.kt`, new `SenderComponents.kt`, new `DeveloperProfile.kt`, 13 new `sender_*.xml` native vectors.
- Supported-platform configuration: app/upgrade-check Gradle files, base theme, removal of redundant `values-v27` theme, `SignApk.java`, Android and signed-upgrade CI API matrices.
- `Updates.kt`: removed unreachable pre-28 package-signature branches only; equivalent checks on supported API 31+ remain.
- Tests: updated DeviceTest; new SenderUiTest, NetworkUiTest and DeveloperProfileTest; isolated recording/SSH helpers, structured event recorder and native-test runner.
- Documentation: README, CHANGELOG, SIGNING, TEST_REPORT, this report and MIT notices in the source and packaged license assets.

`Model.kt`, `Transport.kt`, `Storage.kt` and AndroidManifest.xml are byte-identical to the base commit. `SenderViewModel.kt` has one targeted cancellation-finalization fix: the existing final state reset now completes inside a non-cancellable scope, so Stop cannot leave the UI marked as sending. Timing, cursor, authentication, data and protocol logic remain unchanged. No other platform branch was edited. The evidence bundle includes a complete changed-file manifest and a patch including new files.

## 5. Before-and-after screenshots

Actual emulator captures are included in the companion QA bundle: baseline and final Sender/About at the same 360×720dp viewport, narrow-phone Humanise/Settings/live transmission states, and font-scale/large-window/night-mode captures where listed in the evidence index. They are application screenshots, not mockups. See [SCREENSHOTS.md](/Users/prateekdubey/Documents/ChatGPT/GhostKeys-Android-Sender-Redesign-QA/SCREENSHOTS.md) for before/after images and links to the inspected captures.

## 6. Figma

Not used: the supplied specification maps directly to native Compose and small bundled vector paths. Tabler outline paths retain MIT attribution with their pinned upstream revision in THIRD_PARTY_NOTICES.md.

## 7. Build verification

JDK 17.0.21, Gradle 8.13 and Android SDK/build tools 36.0.0 were used locally. Native QA used isolated arm64 API31/API36 Google APIs emulators with Hypervisor Framework, SwiftShader, two virtual CPUs and 4096MB guest RAM, on an arm64 macOS host with 36GiB RAM. No physical-device performance claim is inferred from that setup. The official Gradle distribution checksum was verified against the repository pin. Debug APK, Android test APK, unsigned release APK, JVM tests and Android Lint completed successfully. Android Lint: **0 errors, 46 existing warnings**; the validated baseline had 47 (the OldTargetApi warning no longer occurs). No dependency update was introduced to suppress warnings.

The debug APK uses a development certificate and is for an emulator/separate test installation. It cannot upgrade the official production-signed app. The release APK is unsigned. Production credentials/keystore and the owner's running receiver were not used or changed.

## 8. Testing summary

| Check | Result | Evidence / scope |
|---|---|---|
| JVM playback/model validation | 5 passed | Final source; exact whitespace/counts, independent random streams, pause/cursor, uncertain ACK, input/version rules |
| API 31 native acceptance | 13 distinct cases have passing evidence | Reused unaffected cases from the full run; final DeviceTest and three SenderUiTest cases passed together; native editing passed once more. `native-api31-final/coverage.json` maps each result. |
| API 36 native acceptance | 13/13 passed in one final run | 67.424 seconds; final debug/test APKs; fresh XML generated after successful instrumentation |
| Actual encrypted SSH and recording receiver | Passed on both APIs | Password/encrypted Ed25519 key, host approval/reconnect/changed-key rejection; three UI connection/arm/disarm cycles; refused-endpoint recovery |
| Actual transmitted events | Both exact sessions passed on both APIs | Correction/Backspace, consecutive spaces, Return and emoji; 89-code-point UI session retained exact position across pause/resume/background; Stop emitted no countdown text |
| Editing and settings | Passed | All six toolbar actions/counts; input/IME, numeric external updates and incomplete edits, preference persistence, Save/Cancel/recreation and encrypted/memory-only secrets |
| Update security / installer | Passed on both APIs | Discovery/private auth and digest/size/package/version/cert rejection; staging cleanup and native installer confirmation/cancel |
| LinkedIn intent and failure paths | Passed on both APIs | Exact owner URL; no extras; browser-missing/device-policy paths; About action present |
| Accessibility/layout | Passed within inspected matrix | 48dp editing targets, equal connection targets including 2× font-scale test, status descriptions, selected-tab semantics; actual captures at 320dp/360dp phones, 2× fonts, landscape 720×360dp, API31 720×1000dp and API36 800×1000dp windows; existing light theme retained with OS night mode |
| Build/static/package checks | Passed | Debug/test/unsigned-release builds, XML/Python/shell parsing, whitespace check, min31/target36 manifest, unchanged native binaries and 16KB ZIP alignment |
| Working-copy secret scan | Passed | Gitleaks 8.30.1; current source snapshot, redacted output, no leaks |

**Current unresolved test failures: none.** Earlier failed development runs are not counted as successful. API31 coverage deliberately reuses still-valid unaffected results; it is not described as a single run of all final-binary cases. API36 provides that final complete-run check.

**Not executed / not certified:** physical devices and every OEM/API 32–35 UI variant, TalkBack/manual assistive-technology sessions, live Wi-Fi roaming/drop scenarios, formal participant studies, prolonged soak/exhaustive heap analysis, battery/power/thermal testing, physical-GPU rendering, and a production-signed upgrade of this working copy. The newer workflows were not executed remotely. Below-31 testing was intentionally excluded. Figma was unnecessary. Unchanged desktop branch results and the same-day dependency audit were reused only within their original scope.

Earlier failed development attempts are retained as such; they do not count as passing evidence. Test repairs addressed permitted ellipsis, exact-versus-substring count matching, actual visible checkbox state, IME dismissal for toolbar interaction, and device/frame-clock synchronization. An early test-APK installation raced its rebuild; final installation was sequenced after confirmed build completion. Test harness corrections did not change typing/SSH/storage business logic. Separately, the new Stop probe exposed an existing finalization race; the targeted state-cleanup fix and its regression outcome are recorded below.

## 9. Android compatibility

App and upgrade harness declare minSdk 31, compileSdk/targetSdk 36. The built release manifest confirms these values and unchanged package/version/permissions. Future native CI matrices are 31/35/36; those workflow edits were not pushed/executed. Actual local API results are listed above. API 32–35 and physical/OEM variants were not exhaustively retested; API 31 and 36 represent the support floor and current target. Historical API 35 backend/security results apply only to unchanged logic, not new visual layout. No API below 31 was booted or tested for this redesign.

## 10. Performance and resources

| Measured metric | Validated base | Final working copy | Change |
|---|---:|---:|---:|
| First-draw median (ms) | 1,135 | 1,109 | -2.29% |
| Idle median PSS (KiB) | 71,310 | 71,004 | -0.43% |
| Debug APK (bytes) | 15,107,614 | 15,276,434 | +1.12% |
| Unsigned release APK (bytes) | 11,802,156 | 11,777,020 | -0.21% |
| PSS after 20 About cycles (KiB) | 84,948 | 85,668 | +0.85% |

Idle CPU samples were approximately 0–0.5% of one virtual CPU in both builds. The final median rounded to 0%; a 100 Hz clock over two seconds has approximately 0.5 percentage-point granularity, so this is not evidence of a 100% reduction. Startup/RAM differences are small and should be treated as sampling noise rather than proven improvements.

The exploratory software-rendered About-loop frame proxy was slower: median 34→42ms, p90 85→113ms, p95 unchanged at 150ms. Startup-frame medians varied 44–61ms in the baseline and 42–53ms in the candidate. Modern jank counters reported zero while legacy counters reported high jank and GPU percentile counters were unusable on this software renderer. This is a rendering-performance uncertainty requiring hardware validation; smooth 60fps or absence of rendering regression is not certified. No new animation was introduced.

Twenty-cycle retention: baseline 76,362→84,948KiB; candidate 76,319→85,668KiB. Both grew through this short loop; this does not establish a leak-free steady state. UID network counters in each native network test cover three SSH connections and other app traffic, including update checks; elapsed send time includes intentional UI/lifecycle pauses, so neither is a pure payload-bandwidth or key-latency benchmark.


The baseline is the debug/unsigned-release artifacts from the exact validated base source. Measurements use the same API 31 arm64 emulator, software GPU, 360×720dp viewport and three cold-start/idle samples, with no concurrent Gradle build during valid measurement. `am start -W TotalTime` is first-draw time, not completion of the unchanged two-second logo. CPU is percent of one virtual CPU over a two-second idle window. PSS is Android-reported KiB. These small, shared-host emulator samples are not physical-device power or latency guarantees.

Twenty repeated About open/close cycles provide bounded retention/interaction evidence, not proof that every memory leak is absent. Frame statistics are retained, but software rendering/test input cannot certify production refresh-rate smoothness. Physical battery drain, power, thermal throttling, exhaustive heap/leak analysis, prolonged background soak and every network latency profile were not measured. No new animation, background service or runtime dependency was added.

## 11. Security and functional regression

The exact resolved runtime graph remains the same **98 Maven coordinates/versions** as the 1 December 2026 12:20 UTC OSV audit, which found no applicable advisories. That same-day result was reused after graph equality was checked; it is a point-in-time advisory snapshot, not a guarantee of no vulnerabilities. Current source-only Gitleaks scan and unchanged-core hashes are in the evidence bundle.

Native regression cases cover packaged password/encrypted Ed25519 authentication, explicit host approval, trusted reconnect, changed-key rejection, receiver protocol, checksum/size/package/version/signing identity failures, staged update cleanup, native installer confirmation/cancel, Keystore encrypted preferences and memory-only secrets. New UI tests cover dynamic connection controls, 2× font-scale touch targets, segment semantics/saved values, text editing/counts, receiver arming, real SSH transmission, pause/resume, lifecycle pause, refused endpoint recovery and the LinkedIn intent/failure paths. All key operations target a recording backend; no OS keyboard input was injected.

Manifest permissions are unchanged. The browser intent has no credentials/extras. Security checks were not weakened to facilitate tests. No live owner's credential, GitHub token or production signing key was used. New local QA fixtures are loopback-only, unprivileged and do not create OS users or change system SSH/firewall services.

## 12. Issues identified and resolved

- Automatic DEX storage change inflated APKs: restored prior compression explicitly and rebuilt/rechecked package size/alignment.
- Supported-platform lint identified dead pre-28 branches/obsolete theme qualifier: simplified equivalent API 31+ paths and preserved navigation appearance.
- A native floating selection menu could intercept the custom Cut control after Select all: clear editor focus before the custom selection action, retaining its selection and all six clipboard operations. Repeat native editing checks passed after the fix.
- Small-caption contrast and narrow toolbar touch area conflicts: darkened small-label fills/text, retained 48dp targets and wrapped editing groups.
- Numeric fields could retain their initial displayed value after external/restored configuration changes: synchronize valid incoming values while retaining incomplete/invalid user edits; add a focused regression case.
- Status-bar icons lacked contrast in a native capture: explicitly request dark controls on the existing light background.
- Stop cleanup race exposed by new Sender QA: returning from non-cancellable IO cleanup into a cancelled job could skip the final `sending=false` reset. The existing cleanup and state reset now share one non-cancellable scope; transmission, ACK/cursor and protocol behavior are unchanged.
- Native QA runner now removes its previous generated XML before execution, so a failed rerun cannot leave a stale success report. Final coverage is derived from actual instrumentation status, not an old XML file.
- New test expectations/synchronization issues: corrected the harness and reran affected cases; earlier failed logs are not represented as successes.

## 13. Outstanding inputs and limitations

The LinkedIn input is resolved. No design input or essential implementation blocker remains. Independent LinkedIn page-content verification, physical devices, OEM/browser policies, formal participant usability studies, exhaustive API/density combinations, long-duration/battery tests and production-signed upgrade validation of this unreleased working copy remain outside completed local evidence. Existing lint metadata/style warnings remain documented. The slower software-rendered About frame proxy needs physical-GPU acceptance; it is not silently classified as a pass. The rapid pre-coroutine-start cancellation edge is not exhaustively stress-tested; the tested countdown cancellation and state cleanup pass. Android Settings retains its previous UI as required by scope. The published v2.0.0 signed-upgrade evidence is historical; it does not certify a newly signed redesign artifact.

## 14. Production-readiness assessment

The requested implementation and available local functional/UI/security validation are complete. The final native suite passes on API36, with all 13 API31 cases supported by executed passing evidence and relevant final reruns. The Sender cleanup, numeric-state display and selection-menu issues identified during this work were resolved. No release-blocking functional failure remains in the executed checks.

The local QA phase was ready for device acceptance, with the measured software-renderer frame uncertainty and unexecuted physical-device/battery/long-soak checks explicitly outstanding. It is **not an unconditional production performance or universal-device certification**. A later owner request authorized a 2.0.1 release. The local QA results here do not alone certify the published artifact.
