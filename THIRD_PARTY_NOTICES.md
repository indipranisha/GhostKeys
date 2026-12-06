# Third-party notices

GhostKeys is Apache-2.0 licensed. Preserve LICENSE and NOTICE when redistributing it.

## Apache MINA SSHD

`org.apache.sshd:sshd-core` and `sshd-common` 2.20.1 are provided by the Apache Software Foundation under Apache License 2.0. Project: https://mina.apache.org/sshd-project/ . The exact Apache license and notice are bundled under APK assets/licenses. GhostKeys embeds a restricted server configuration; Apache does not certify this Android integration.

## SLF4J

`slf4j-api`, `slf4j-nop` and `jcl-over-slf4j` 1.7.36 are MIT licensed. Project and license: https://www.slf4j.org/license.html . Copyright (c) 2004–2022 QOS.ch and contributors. The MIT license permits use, copying, modification, merging, publication, distribution, sublicensing and sale, subject to preserving the copyright and permission notice. Software is provided AS IS without warranty; the full MIT notice is bundled under APK assets/licenses/SLF4J-MIT.txt.

## Test-only SSH client

`com.github.mwiede:jsch` 2.28.0 is BSD-3-Clause licensed and used only by JVM/instrumentation tests. It is not a production APK dependency. Project: https://github.com/mwiede/jsch . Third-party SSH client tests are independent of the embedded Apache server implementation.

The existing GhostKeys logo is retained from the project assets. No new raster, font or runtime library dependency is introduced by the UI refresh.

## Lucide receiver icons

Native Android vector drawables reuse the Mac receiver’s pinned Lucide icon family at revision `2f44fd7ca3943a86f73de4416ab316c8261eb232`. Geometry and source metadata are recorded in [RECEIVER_ICON_SOURCES.json](RECEIVER_ICON_SOURCES.json); the full upstream license is bundled in APK `assets/licenses/LUCIDE-LICENSE.txt`. No downloaded icon font or runtime asset service is required.
