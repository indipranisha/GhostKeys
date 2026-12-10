# Cross-platform parity fixes — unpublished candidate

Date: 10 December 2026. Version metadata remains 2.4.0. This source differs from the published 2.4.0 release. No new version, tag, GitHub push or stable release is authorized until cross-platform acceptance is complete.

## Fixed in this candidate

- Windows Receiver installer now copies profile/Help and usage-metrics modules plus Analytics metadata. Isolated installed-entry import checks cover all six desktop installers without borrowing the source checkout.
- All six desktop roles share the same UI, icon-size loader, brand rendering, tray implementation and launch animation. Mac Receiver now uses the clear borderless native Mac splash, matching Mac Sender. Compact controls, logo sizing, About Escape handling and native window-control hiding are ported where applicable.
- Receiver Settings has a single-instance guard, compact top-right Cancel cross, explicit Save, Escape without saving and hidden native macOS controls. Desktop receiver Disconnect shortcuts and role-filtered Help now match registered actions.
- Desktop updates include tracked offline knowledgebase Markdown and Analytics metadata, reject symlink destinations/sources and missing support modules before installation, and restore nested guide files if launcher refresh fails. They preserve settings, secrets, local checkout edits and role locking.
- Sender Linux/Windows/iOS source bases fast-forwarded to their already-published canonical tips, preserving the remote Windows connectivity fix, Android settings-test synchronization and iOS dependency-resolution retry. Existing unrelated local edits remain intact.
- Feature matrices describe batch 2–128, default 16, with legacy receiver negotiation capped at 64. Named iOS Receiver token profiles are correctly distinguished from the ephemeral active keyboard/companion token.
- Acknowledged connection/arming and successful Sender completion events are instrumented where observable. Android event throttling is process-wide across UsageMetrics instances. Default-off consent, redaction, short timeouts, redirect rejection and silent offline dropping remain intact.
- Android scanner/update errors and desktop connection/update/control errors route through coded redacted diagnostics. The iOS Sender settings error no longer exposes raw exception details.
- Android Sender header now keeps the brand readable on narrow/double-font screens and retains the action touch targets, with a subtle logo shadow.
- Android About assertions use the role/version label inside the dialog, avoiding both the retired wording and a false duplicate match with the header. The full device-test script now expects the 18 current tests rather than the old 14 and names the added profile/metrics checks.

## Preserved behavior and intended platform differences

Labeled slider toggles remain the approved style. Sender batch limits are 2–128/default16; Humanise stays receiver-paced and read-only while Batch is selected. Authentication, host-key verification, focus guards, character order, cancellation, acknowledged transfer accounting and no automatic replay after uncertain acknowledgements are preserved.

Desktop editing actions have text labels; mobile editing actions are icons. OS usernames/passwords cannot be managed or recovered by GhostKeys. Profiles save app-owned credentials; Android Receiver's password verifier is not recoverable plaintext. iOS Receiver uses an HTTPS relay and selected keyboard extension, with Full Access, rather than a built-in SSH server. Its companion app cannot observe another process's live connection/arming state; no misleading connection or completion metrics are inferred from a setup probe. Receiver completion is not inferred from Stop/disconnect. Best-effort metrics are sampled and must not be used as lossless transfer counters.

## Candidate installation packages

Desktop: `python3 prepare_candidate.py OUTPUT_FOLDER` on the role checkout prepares a role-specific ZIP with a local-source click/terminal installer. On macOS it additionally prepares an unsigned setup PKG. These packages bundle the actual unpublished candidate runtime; they do not fetch the older published application. OS prerequisites and Python dependencies still need the documented supported environment and internet access. Keep the extracted source folder for updates. Mac PKG setup persists a user-owned source copy before installation so future Git operations work.

Windows Receiver requires Administrator. Windows ZIP/CMD is not a signed MSI/EXE. Mac PKG is unsigned, not notarized, and installs a candidate setup launcher; running that launcher installs the app. No claim of offline dependency installation is made. Packaged Git metadata disables file-mode tracking so Windows/ZIP extraction does not create spurious local changes. It is a newly generated local candidate snapshot with the official public remote; no original history, account settings, private key, runtime profile or local source edits outside the approved payload are copied.

Android preview APKs use a separate `.preview` package and debug signing. They can be installed for testing alongside stable apps; they do not upgrade stable signing identities. Unsigned release APKs require the correct existing production key before they can update installed stable applications. Never uninstall a stable app just to bypass a signature mismatch.

iOS development-signed candidate IPAs are limited to the registered device and embedded profile expiry. Simulator archives do not install on phones. These are not TestFlight/App Store packages. See the candidate artifact directory's BUILD_MANIFEST.json for actual signing/profile checks and checksums. Existing provisioning is reused; no permanent-installation claim is made.

See CROSS_PLATFORM_VALIDATION.md for executed checks, exclusions and remaining gates. Install candidate packages manually: published update checks will not offer unpublished changes with unchanged version metadata.

## Remaining coordinated release gates

- Native Linux/Windows fresh installation, OS credential storage, backend/permission, UI, shortcuts, tray restore and upgrade acceptance. Portable tests executed on macOS do not establish native acceptance. The known Debian SSH destination was unreachable during this pass.
- Physical Android exact typing, permission/profile/consent lifecycle and upgrade acceptance. The Android emulator is disposable and does not replace a physical phone.
- Full physical iPhone Sender and Receiver relay/keyboard exact-text tests, Humanise/Batch pause/resume, Stop/Disarm and interruption handling. Limited Sender unit/editor tests and Receiver launch are not full end-to-end acceptance.
- Complete interactive Mac scaling, all shortcuts, protected-store and tray acceptance against an installed final candidate; no working Mac installation is replaced by package preparation.
- New real LAN/Cloudflare performance benchmark and application-wide CPU/RAM/battery profiling. No Cloudflare configuration changes are made.
- Correct production signing, platform acceptance and one coordinated version/release decision, then GitHub/Wiki publication. No release is published here.
