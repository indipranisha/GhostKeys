# GhostKeys 2.1.1 release scope

The stable 2.1.0 baseline contains six desktop roles. Version 2.1.1 updates the creator credit and adds linked installation, usage and known-issue guides. Each included desktop role requires successful native CI on its final code. Role tags pin the corresponding commit; the global tag pins sender-linux.

Android and iOS code uses version 2.1.1 but remains candidate code. Android receiver requires physical external-SSH interoperability and distribution signing checks. Android sender official updates require the original production key. iOS sender needs physical SSH interoperability and Apple signing. iOS receiver is a custom-keyboard prototype without remote network delivery. Simulator success is not stable mobile acceptance.

See [documentation index](DOCUMENTATION.md), [known issues](KNOWN_ISSUES.md), and [test evidence](TEST_REPORT.md). Historical 2.1.0 plans describe earlier checkpoints and do not establish current release readiness.

Transport update: the iOS receiver now has an HTTPS relay and live simulator remote insertion evidence. The earlier statement that transport is missing is superseded by TRANSPORT_SETUP.md and TEST_REPORT.md; physical-device and signing gates remain open.
