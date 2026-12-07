# GhostKeys architecture

The Sender composes text, sets timing and tracks acknowledged progress. In Network mode it authenticates over SSH, verifies the host key, and forwards requests to a loopback receiver endpoint. The Receiver authenticates the session token and checks its armed state before applying text to the focused target.

```mermaid
flowchart LR
    S["Sender · text and timing"] -->|"Authenticated SSH and local port forwarding"| H["SSH host · desktop OS service or Android built-in service"]
    H -->|"Loopback connection"| R["Receiver · token check and arming"]
    R --> I["Desktop input API or selected Android input method"]
    I --> F["Focused application"]
```

## Network transfer

```mermaid
sequenceDiagram
    participant S as Sender
    participant H as SSH host
    participant R as Receiver
    participant F as Focused input
    S->>H: Verify host key and authenticate
    S->>R: Authenticate receiver session through SSH forward
    Note over R: Receiver must be armed for input
    S->>R: Send character or paced batch through SSH
    R->>F: Apply input operations
    R-->>S: Return operation acknowledgement through SSH
```

An acknowledgement reflects the receiver input operation. The target app controls how it renders, transforms, or saves the text. After an uncertain acknowledgement, inspect the destination before resending.

## iOS Receiver

```mermaid
flowchart LR
    S["Network Sender"] -->|"SSH to relay host"| R["Trusted Mac or Linux relay"]
    K["Selected GhostKeys keyboard"] -->|"Initiates HTTPS polling"| R
    R -->|"Command in HTTPS response"| K
    K -->|"Text document proxy"| F["Focused iOS field"]
    K -->|"Acknowledgement over HTTPS"| R
    R -->|"Acknowledgement through SSH"| S
```

The relay sees the text it forwards and uses separate sender and keyboard tokens. The iOS keyboard must be selected and armed and requires Full Access for the relay connection. Android Bluetooth mode uses a separate path where a compatible Android Sender sends HID reports directly to a paired host.

[Batch protocol](BATCH_PROTOCOL.md) · [iOS transport setup](https://github.com/indipranisha/GhostKeys/blob/receiver-ios/TRANSPORT_SETUP.md) · [Platform capabilities](FEATURE_MATRIX.md)
