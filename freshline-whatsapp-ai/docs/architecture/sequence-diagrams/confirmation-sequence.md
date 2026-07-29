# Order Confirmation Sequence

```
Chef → Button Click → Orchestrator → Delivery Slot Agent → List Picker → Chef
```

```mermaid
sequenceDiagram
    participant Chef
    participant Twilio
    participant Orchestrator
    participant Address as Address Agent
    participant Delivery as Delivery Slot Agent

    Chef->>Twilio: Taps "Confirm"
    Twilio->>Orchestrator: Button payload confirm_order
    Orchestrator->>Address: resolve address
    Address-->>Chef: "Same or new address?" (buttons)
    Chef->>Orchestrator: "Same address"
    Orchestrator->>Delivery: send slot picker
    Delivery->>Twilio: WhatsApp list picker (slots)
    Twilio->>Chef: Delivery slot options
    Chef->>Orchestrator: Selects slot
    Orchestrator->>Delivery: payment method picker
    Chef->>Orchestrator: Selects payment method
```
