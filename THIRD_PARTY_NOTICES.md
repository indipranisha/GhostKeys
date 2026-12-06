# Third-party notices

GhostKeys is Apache-2.0 licensed. Preserve LICENSE and NOTICE when redistributing it.

## Apache MINA SSHD

`org.apache.sshd:sshd-core` and `sshd-common` 2.20.1 are provided by the Apache Software Foundation under Apache License 2.0. Project: https://mina.apache.org/sshd-project/ . The exact Apache license and notice are bundled under APK assets/licenses. GhostKeys embeds a restricted server configuration; Apache does not certify this Android integration.

## SLF4J

`slf4j-api`, `slf4j-nop` and `jcl-over-slf4j` 1.7.36 are MIT licensed. Project and license: https://www.slf4j.org/license.html . Copyright (c) 2004–2022 QOS.ch and contributors. The MIT license permits use, copying, modification, merging, publication, distribution, sublicensing and sale, subject to preserving the copyright and permission notice. Software is provided AS IS without warranty; the full MIT notice is bundled under APK assets/licenses/SLF4J-MIT.txt.

## Test-only SSH client

`com.github.mwiede:jsch` 2.28.0 is BSD-3-Clause licensed and used only by JVM/instrumentation tests. It is not a production APK dependency. Project: https://github.com/mwiede/jsch . Third-party SSH client tests are independent of the embedded Apache server implementation.

The existing GhostKeys logo is retained from the project assets. The 2.2.1 styling refresh introduced no new runtime library. The 2.2.2 QR encoder and reused About assets are listed below.

## Lucide receiver icons

Native Android vector drawables reuse the Mac receiver’s pinned Lucide icon family at revision `2f44fd7ca3943a86f73de4416ab316c8261eb232`. Geometry and source metadata are recorded in [RECEIVER_ICON_SOURCES.json](RECEIVER_ICON_SOURCES.json); the full upstream license is bundled in APK `assets/licenses/LUCIDE-LICENSE.txt`. No downloaded icon font or runtime asset service is required.

## Pairing QR encoder and shared About icons

ZXing core 3.5.4 is bundled for offline QR generation, under Apache-2.0. Exact upstream LICENSE/NOTICE files are in APK assets/licenses/ZXING-*.txt. No camera, extra network permission or external QR service is introduced. An OSV query returned no known advisory matches at assessment time; this is not a security certification.

About reuses the Android Sender's Fluent update/repository PNGs (Microsoft Fluent UI System Icons revision a3de63245b4fa49c30e20d9838593a105affe774, MIT) and LinkedIn vector. The Microsoft permission/copyright notice is bundled in assets/licenses/FLUENT-MIT.txt; The LinkedIn glyph reuses the sender's Tabler brand vector (revision 61253b1946364dd4bb187b423eb43ff5b52ed8fd); its complete MIT notice is bundled in assets/licenses/TABLER-LICENSE.txt.
