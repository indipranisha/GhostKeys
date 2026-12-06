# iOS hardware testing — outstanding

No iPhone or iPad has been identified for this build. Both `sender-ios` and `receiver-ios` are **hardware untested**. Build/compile success and simulator-target packages must not be described as device testing or production readiness. Local iOS verification was compile-only. Existing CI security, portable-protocol and simulator checks remain enabled; they must not be represented as physical-hardware testing.

At each build update, request an iPhone/iPad model and iOS version for testing. Continue until the user explicitly identifies the hardware to test or asks to stop requesting it. Current user response: **No iOS hardware available yet**. No stop-request instruction has been received.

When hardware is supplied, validate signing/install, Keychain persistence, SSH host-key verification, local-network access, focus changes, keyboard Full Access/relay lifecycle, exact characters/spacing/Return, 2/64-character bounds, combined random pauses and corrections, Pause/Resume, Stop/Disarm, network interruption and no replay after ambiguous acknowledgements. Record hardware, OS and source commit before marking either iOS role tested.
