# Installed application names

Production application labels are **GhostKeys Sender** and **GhostKeys Receiver**. Package IDs, bundle IDs, SSH/HID device identities and saved settings are unchanged. Optional isolated test flavors keep a **Sender Preview** or **Receiver Preview** suffix so they cannot be mistaken for the regular app. Installer “Setup” names and the iOS keyboard extension are not separate main applications.

| Canonical branch | Installed app label | Source of truth |
|---|---|---|
| sender-android | GhostKeys Sender | app/build.gradle.kts → appLabel → AndroidManifest.xml |
| receiver-android | GhostKeys Receiver | app/build.gradle.kts → appLabel → AndroidManifest.xml |
| sender-ios | GhostKeys Sender | project.yml → CFBundleDisplayName / PRODUCT_NAME |
| receiver-ios | GhostKeys Receiver | project.yml → CFBundleDisplayName / PRODUCT_NAME |
| sender-linux | GhostKeys Sender | desktop.py → native app bundle / Start menu shortcut / desktop entry |
| receiver-linux | GhostKeys Receiver | desktop.py → native app bundle / Start menu shortcut / desktop entry |
| sender-macos | GhostKeys Sender | desktop.py → native app bundle / Start menu shortcut / desktop entry |
| receiver-macos | GhostKeys Receiver | desktop.py → native app bundle / Start menu shortcut / desktop entry |
| sender-windows | GhostKeys Sender | desktop.py → native app bundle / Start menu shortcut / desktop entry |
| receiver-windows | GhostKeys Receiver | desktop.py → native app bundle / Start menu shortcut / desktop entry |

The desktop and iOS app labels already complied and were retained. Android Sender's former plain “GhostKeys” label is corrected in the 2.2.2 review build, with no package-ID change. Existing installed apps acquire label changes only after installing an updated build; this document does not rename already downloaded historical binaries or claim new native builds on unavailable systems.
