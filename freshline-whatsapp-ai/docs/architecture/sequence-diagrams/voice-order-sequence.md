# Voice Order Sequence

```
Chef → Twilio → Orchestrator → Transcription Agent → Intent Agent
     → Catalog Agent → Order Builder → Orchestrator → WhatsApp Buttons
```

```mermaid
sequenceDiagram
    participant Chef
    participant Twilio
    participant Orchestrator
    participant Transcription
    participant Intent
    participant Catalog
    participant OrderBuilder as Order Builder

    Chef->>Twilio: Voice note ("2 boxes of tomatoes")
    Twilio->>Orchestrator: Webhook (audio URL)
    Orchestrator->>Transcription: transcribe(audio)
    Transcription-->>Orchestrator: "2 boxes of tomatoes"
    Orchestrator->>Intent: classify(text)
    Intent-->>Orchestrator: intent = add
    Orchestrator->>Catalog: match("tomatoes")
    Catalog-->>Orchestrator: SKU FL-TOM-001
    Orchestrator->>OrderBuilder: add_item(sku, qty)
    OrderBuilder-->>Orchestrator: updated order
    Orchestrator->>Twilio: WhatsApp buttons (Confirm / Edit / Cancel)
    Twilio->>Chef: Order summary + buttons
```
