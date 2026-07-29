# Agent Boundaries

Each agent owns exactly one responsibility. No agent reaches into another
agent's domain; all cross-agent data flows through `FreshlineState`.

| Agent | Owns | Does not own |
|---|---|---|
| Orchestrator | Message routing, conversation state, rendering buttons/list pickers | Business logic of any sub-agent |
| Transcription | Whisper transcription, noise reduction, accent normalization | Intent interpretation |
| Intent | Intent classification (add, edit, remove, confirm, address, delivery slot, payment, order status) | Catalog matching or order mutation |
| Catalog | Vector search, SKU lookup, MOQ validation, substitutions | Quantity conversion |
| Quantity | Converting chef language (boxes, cartons, trays, kg, packs) into SKU units | SKU selection |
| Order | Order state machine (add/edit/remove), MOQ compliance | Address or delivery decisions |
| Address | Saved address memory, "same or new?", validation | Delivery slot selection |
| Delivery | Delivery slot list picker, slot selection, payment method selection | Invoice generation |
| Invoice | Order ID, totals, VAT, invoice JSON | Dashboard communication |
| Dashboard | Pushing orders, conversation logs, and status updates to the dashboard | Order construction |
