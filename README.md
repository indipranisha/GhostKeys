# GhostKeys

**Historical hardware evidence: iOS Sender and Receiver 2.5.1 passed the documented exact-text workflows on 11 December 2026. The 2.6.0 release preserves that logic; no fresh physical-device pass is implied.** See [the physical-device report](IOS_HARDWARE_VALIDATION_2.5.1.md) for test boundaries, evidence and remaining gaps.


## Start here — iOS Sender

[Complete instruction set](INSTRUCTIONS.md) · [All ten OS/role guides](BUILD_GUIDE.md) · [Installation](HOW_TO_INSTALL.md) · [Usage](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md).

Release build **2.6.0**. See [release changes and distribution limits](RELEASE_2.6.0.md) and the verification records attached to the release.

![GhostKeys — Input without boundaries. A sender and receiver exchange keyboard input over SSH.](ghostkeys-banner.png)

**Input without boundaries.**

**Send text securely from one device. Watch it type on another.**

GhostKeys is an open-source, cross-platform remote input project that lets one device transmit text to another and reproduce it as keyboard input at the destination. Network mode uses authenticated SSH.

**Built by one. Open to everyone.**

[Project website](https://ghostkeys.prateekdubey.in/) · [Video library](https://github.com/indipranisha/GhostKeys/wiki/Video-Library)

[Get Started](#getting-started) · [How It Works](#how-it-works) · [Contribute](#contributing) · [Documentation](#documentation)

**This branch contains the iOS Sender.**

[Install and download for all platforms](GETTING_STARTED.md) · [This branch’s downloads](DOWNLOADS.md) · [Installation and permissions](HOW_TO_INSTALL.md) · [How to use](HOW_TO_USE.md) · [Known issues](KNOWN_ISSUES.md)

[Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Report a vulnerability](SECURITY.md)

---

## 🎬 Demo

![GhostKeys animated demonstration](docs/media/GhostKeys-Demo.gif)

[Download demo video (MP4)](docs/media/GhostKeys-Demo.mp4)

*Illustrated workflow showing paste, connect, arm and live typing.*

---

## ✨ What is GhostKeys?

A keyboard is normally tied to the computer in front of you.

**GhostKeys asks a different question: what if input could come from somewhere else?**

Write or paste text on one device, send it through an authenticated SSH connection, and have another computer type that text into the application currently in focus.

No shared clipboard service.\
No application-specific integration.\
No proprietary cloud platform.

Just an open-source sender, an explicitly armed receiver, and a secure connection between them.

GhostKeys started as an independent experiment in cross-device input. It is now an invitation to developers, accessibility researchers, automation enthusiasts, security engineers, designers, and curious builders to explore what programmable input can become.

> **GhostKeys is committed to remaining permanently open source. The project’s source code and future releases will remain publicly available under the [Apache License 2.0](LICENSE), with the freedom to use, study, modify, and redistribute the code under that license.**

---

## 🌍 Why GhostKeys?

Most software integrations assume the destination application exposes an API.

Many applications do not.

GhostKeys operates at a different layer: **input itself**.

That makes it interesting not only as a remote typing tool, but also as a foundation for experimentation around:

- ♿ **Accessibility & assistive input**
- 🧪 **Software testing and QA**
- 🤖 **AI and agent-assisted workflows**
- 🔄 **Cross-device productivity**
- 🖥️ **Legacy application interaction**
- 🧰 **Developer automation**
- 🔬 **Human-computer interaction research**
- 🌐 **Device interoperability**

GhostKeys does not claim to solve all of these use cases today.

The project exists so the open-source community can help discover which ones are worth building.

---

## 🚀 What GhostKeys Can Do

### Secure cross-device text input

Transmit text from a sender device to a receiver through SSH and reproduce it using native keyboard events.

### Cross-platform roles

GhostKeys is designed around independent sender and receiver roles so different operating systems can work together.

Sender and Receiver branches are available for Linux, Windows, macOS, Android, and iOS. See the [branch chooser](#project-architecture) and [feature matrix](FEATURE_MATRIX.md) for platform requirements and differences.

### Explicit receiver control

Remote input is not silently enabled.

The receiver can be:

- Armed
- Disarmed
- Paused
- Resumed
- Stopped
- Disconnected

The receiving user remains in control of whether input is accepted.

### Humanised typing

GhostKeys can vary typing behaviour instead of sending every character at exactly the same interval.

Available controls include:

- Configurable typing speed
- Timing variation
- Random pauses
- Corrected typing mistakes
- Character and batch transfer modes

These features are useful for testing, demonstrations, accessibility experiments, and realistic input simulation.

### Live transfer state

Both endpoints expose connection and transfer information so users can understand what GhostKeys is doing while a session is active.

### Credential protection

Remembered credentials use the operating system's credential store where supported rather than a plaintext fallback.

### Update support

Desktop builds can check the public repository for newer stable releases without blocking application startup.

---

## How It Works

GhostKeys separates the system into two simple roles:

```text
┌────────────────────────────┐
│ Sender                     │
│                            │
│ Write / paste text         │
│ Configure timing           │
│ Start transfer             │
└────────────────────────────┘
              │  Authenticated SSH
              ▼
┌────────────────────────────┐
│ Receiver                   │
│                            │
│ Arm input                  │
│ Receive text               │
│ Generate keyboard events   │
└────────────────────────────┘
              │
              ▼
┌────────────────────────────┐
│ Focused application        │
│                            │
│ Editor                     │
│ Terminal                   │
│ Browser                    │
│ Other text field           │
└────────────────────────────┘
```

The destination application does not need a GhostKeys plugin or API integration.

From its perspective, text arrives through keyboard input.

---

## 🔐 Security Model

Remote input should never be invisible or uncontrolled.

GhostKeys is therefore designed around several explicit security boundaries.

### SSH transport

Network mode uses SSH. The iOS Receiver also uses a trusted HTTPS relay to reach the selected GhostKeys keyboard.

### Host verification

The sender verifies the receiver's SSH host identity rather than silently accepting changed host keys.

### Receiver authentication

Receiver sessions use a token that should be shared privately between trusted endpoints.

### Explicit arming

A connected receiver does not automatically imply permission to type.

Input acceptance is controlled independently through the receiver's armed/disarmed state.

### Secure credential storage

Where supported, stored credentials are protected using the operating system credential store.

### Sensitive-data handling

GhostKeys is designed not to log pasted text or authentication secrets.

> **Important:** GhostKeys generates operating-system keyboard events. It is not a physical USB HID device and does not bypass secure login desktops, firmware screens, operating-system security boundaries, or other protected input environments.

Security improvements, threat modelling, protocol review, and responsible disclosure are especially welcome from contributors.

---

## Project Architecture

GhostKeys uses role-specific branches so each installation contains the implementation relevant to that endpoint.

| Platform | Sender | Receiver |
|---|---|---|
| Linux | [`sender-linux`](https://github.com/indipranisha/GhostKeys/tree/sender-linux) | [`receiver-linux`](https://github.com/indipranisha/GhostKeys/tree/receiver-linux) |
| Windows | [`sender-windows`](https://github.com/indipranisha/GhostKeys/tree/sender-windows) | [`receiver-windows`](https://github.com/indipranisha/GhostKeys/tree/receiver-windows) |
| macOS | [`sender-macos`](https://github.com/indipranisha/GhostKeys/tree/sender-macos) | [`receiver-macos`](https://github.com/indipranisha/GhostKeys/tree/receiver-macos) |
| Android | [`sender-android`](https://github.com/indipranisha/GhostKeys/tree/sender-android) | [`receiver-android`](https://github.com/indipranisha/GhostKeys/tree/receiver-android) |
| iOS | [`sender-ios`](https://github.com/indipranisha/GhostKeys/tree/sender-ios) | [`receiver-ios`](https://github.com/indipranisha/GhostKeys/tree/receiver-ios) |

Desktop receivers type into a supported desktop session. Android Receiver requires the GhostKeys input method and its built-in SSH server. iOS Receiver uses the selected GhostKeys custom keyboard and a [trusted HTTPS relay](https://github.com/indipranisha/GhostKeys/blob/receiver-ios/TRANSPORT_SETUP.md). Android Sender also offers Bluetooth HID on compatible devices.

---

## Getting Started

### 1. Choose your role

Decide which device will send text and which device will receive it.

### 2. Select the appropriate branch

Example for a Linux sender:

```bash
git clone --branch sender-linux --depth 1 \
  https://github.com/indipranisha/GhostKeys.git

cd GhostKeys
```

### 3. Follow the installation guide

Each role contains installation instructions specific to its platform.

Open the [installation and permissions guide](HOW_TO_INSTALL.md), then follow [How to use](HOW_TO_USE.md). Check [downloads](DOWNLOADS.md) for the matching package and [known issues](KNOWN_ISSUES.md) for platform limits.

### 4. Start the receiver

Start the Receiver for your destination platform and keep its authentication token private. For iOS, complete the [relay and keyboard setup](https://github.com/indipranisha/GhostKeys/blob/receiver-ios/TRANSPORT_SETUP.md) first.

### 5. Configure the sender for Network mode

Enter the receiver's:

- IP address
- SSH username
- SSH credentials
- Receiver token
- Required ports

Verify the SSH fingerprint when connecting for the first time.

### 6. Arm the receiver

GhostKeys will only generate input while the receiver has explicitly been armed.

### 7. Focus the destination

Place the cursor inside the application where text should appear.

Send the text.

Watch it type.

---

## 🎯 Example Uses

GhostKeys can already be useful for straightforward cross-device workflows, while also providing a foundation for more experimental applications.

### Cross-device productivity

Compose text on one machine and enter it into another without using a cloud clipboard.

### Software testing

Exercise text fields with different typing speeds, pauses, character sequences, and input behaviours.

### Accessibility experiments

Explore alternative input devices and interfaces that can ultimately drive keyboard input on another computer.

### Legacy systems

Experiment with applications that accept keyboard input but expose no modern integration API.

### Automation research

Use GhostKeys as an input execution layer in controlled, authorised automation environments.

### AI-agent experimentation

Explore how an AI system could eventually request authorised input on a separate endpoint while keeping the human receiver in control.

---

## ⚠️ Current Limitations

GhostKeys intentionally documents its boundaries.

Current limitations include:

- Secure login desktops and other protected input environments are unsupported.
- Firmware and UEFI environments are unsupported.
- Sleeping receivers cannot accept input.
- Unicode behaviour can vary by operating system, keyboard layout, font, and input method.
- Network interruption can make the final acknowledged input position uncertain.
- Typing throughput depends on network latency and destination processing speed.
- GhostKeys sends OS keyboard events; it does not emulate a physical USB keyboard.
- Some experimental roles or hardware combinations may not yet have full physical-device validation.

If you encounter an unsupported environment, please open an issue with reproducible details rather than assuming the behaviour is universal.

---

## For Developers

Start with the [batch transfer protocol](BATCH_PROTOCOL.md) and the [test report](TEST_REPORT.md). Implementation and test locations vary by branch. The [documentation index](DOCUMENTATION.md) links to the relevant platform and engineering guides.

---

## Documentation

The repository contains dedicated documentation for installation, operation, protocols, performance, releases, and known issues.

Useful starting points:

| Document | Purpose |
|---|---|
| [`INSTALLATION.md`](https://github.com/indipranisha/GhostKeys/blob/sender-linux/INSTALLATION.md) | Platform installation |
| [`HOW_TO_USE.md`](HOW_TO_USE.md) | User workflow |
| [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md) | Limitations and troubleshooting |
| [`DOCUMENTATION.md`](DOCUMENTATION.md) | Documentation index |
| [`BATCH_PROTOCOL.md`](BATCH_PROTOCOL.md) | Batch transfer protocol |
| [`HUMANISED_BATCH.md`](https://github.com/indipranisha/GhostKeys/blob/sender-linux/HUMANISED_BATCH.md) | Humanised transfer behaviour |
| [`PERFORMANCE_VALIDATION.md`](https://github.com/indipranisha/GhostKeys/blob/sender-linux/PERFORMANCE_VALIDATION.md) | Performance validation |
| [`TEST_REPORT.md`](TEST_REPORT.md) | Testing scope |
| [`CHANGELOG.md`](CHANGELOG.md) | Project changes |
| [`BRAND.md`](BRAND.md) | Project identity |
| [`THIRD_PARTY_NOTICES.md`](https://github.com/indipranisha/GhostKeys/blob/sender-linux/THIRD_PARTY_NOTICES.md) | Third-party attribution |

---

## Contributing

GhostKeys was built independently, but its future does not need to be.

This repository welcomes developers, researchers, testers, designers, documentation writers, accessibility specialists, security engineers, and anyone interested in exploring cross-device input.

You do **not** need to redesign the entire project to contribute.

Useful contributions include:

- Fixing bugs
- Improving platform support
- Writing tests
- Reviewing security assumptions
- Improving documentation
- Testing unusual keyboard layouts
- Improving Unicode handling
- Designing better UX
- Exploring accessibility integrations
- Prototyping new sender or receiver platforms
- Improving protocol reliability
- Building developer APIs
- Exploring authorised AI-agent integrations
- Reporting reproducible edge cases
- Suggesting entirely new use cases

### A good first contribution

1. Fork the repository.
2. Pick an issue or small improvement.
3. Create a focused branch.
4. Add or update tests where appropriate.
5. Submit a pull request explaining **what changed and why**.

Constructive criticism is welcome.

If something in GhostKeys can be safer, simpler, faster, more accessible, or more portable, open a discussion or contribute a change.

---

## 🧭 Where Could GhostKeys Go Next?

Some possible directions for community exploration:

- [ ] Additional sender platforms
- [ ] Additional receiver platforms
- [ ] Improved Unicode portability
- [ ] Accessibility integrations
- [ ] Developer SDK / API
- [ ] Headless operation
- [ ] Protocol reliability improvements
- [ ] Richer audit and session visibility
- [ ] Plugin architecture
- [ ] Automation integrations
- [ ] AI-agent interfaces with explicit human authorisation
- [ ] Better device discovery
- [ ] Community-created integrations
- [ ] New ideas we have not imagined yet

This list is deliberately open-ended.

**The most valuable future use case may come from someone who has not discovered GhostKeys yet.**

---

## 🌱 Open-Source Philosophy

GhostKeys is not being built as a closed ecosystem.

Anyone can inspect, modify, fork, and extend the project under the [Apache License 2.0](LICENSE).

The goal is simple:

> Build a useful foundation.\
> Make the boundaries clear.\
> Give people the freedom to experiment.\
> Let the community discover what comes next.

### Built by one. Open to everyone.

If GhostKeys sparks an idea, try it.

If something is missing, build it.

If something is wrong, challenge it.

If you make GhostKeys better, contribute it back so someone else can build on your work too.

---

## ⭐ Support the Project

If GhostKeys is interesting to you:

- ⭐ Star the repository
- 🍴 Fork it
- 🐛 Report bugs
- 💡 Suggest an idea
- 🔧 Submit a pull request
- 🧪 Test it on new hardware
- 📣 Share the project
- 👥 Help another contributor

For an independent open-source project, every useful issue, test result, discussion, and pull request matters.

---

## 📜 License

GhostKeys is open-source software licensed under the **Apache License 2.0**.

See [LICENSE](LICENSE) and [NOTICE](NOTICE) for licensing and attribution requirements.

Third-party components and assets retain their respective licenses and notices.

---

## 👤 Creator

**Prateek Dubey**

Creator and maintainer of GhostKeys.

GhostKeys began as an independently built project and is now open for the global developer community to explore, improve, and extend.

---

### GhostKeys

**Input without boundaries.**

**Built by one. Open to everyone.**

[Star](https://github.com/indipranisha/GhostKeys) · [Fork](https://github.com/indipranisha/GhostKeys/fork) · [Build](#for-developers) · [Contribute](#contributing)


## UI/UX and controls

See the [UI/UX update candidate](UI_UX_UPDATE.md) for the revised controls, platform validation evidence and remaining release gates.

## Help and controls

[Help and knowledgebase](docs/knowledgebase/README.md) · [Error codes](ERROR_CODES.md) · [Shortcuts](SHORTCUTS.md) · [Usage metrics](googleanaytics.md)

Version 2.6.0 includes labeled sliders, batch size 2–128 (default 16), named connection profiles and offline help. Older receivers retain the 64-character negotiated cap. See the release verification records for current coverage and platform limits.

## Version 2.6.0 changes

Version 2.6.0 includes the fixes documented in [PARITY_FIXES_AND_TESTING.md](PARITY_FIXES_AND_TESTING.md). [Historical candidate evidence](CROSS_PLATFORM_VALIDATION.md) retains its original dates and scope; consult the 2.6.0 release records for final CI, signing and package verification. Physical-platform limits are explicit in the release notes.

### iOS signing renewal — 10 December 2026

The renewed development profiles expire on 17 December 2026. See [exact signing limits and dates](DEVELOPMENT_SIGNING.md) and [signed installation](SIGNED_INSTALL.md). The 2.6.0 development-signed IPAs retain these finite profile expiries; publishing does not extend their validity.
