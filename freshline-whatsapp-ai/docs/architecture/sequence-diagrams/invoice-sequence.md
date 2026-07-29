# Invoice Generation Sequence

```
Order Builder → Invoice Agent → Dashboard Agent → Freshline Dashboard
```

```mermaid
sequenceDiagram
    participant OrderBuilder as Order Builder
    participant Invoice as Invoice Agent
    participant Dashboard as Dashboard Agent
    participant FLDash as Freshline Dashboard
    participant Chef

    OrderBuilder->>Invoice: finalized order
    Invoice->>Invoice: generate order ID, totals, VAT
    Invoice-->>Dashboard: invoice JSON
    Dashboard->>FLDash: push order + conversation logs
    FLDash-->>Dashboard: ack
    Dashboard->>Chef: WhatsApp confirmation with order ID + invoice
```
