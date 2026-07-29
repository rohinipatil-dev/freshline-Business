# Backend Architecture

## Overview

The backend is a FastAPI service hosted on Azure Container Apps. It exposes
the Twilio WhatsApp webhook and runs the LangGraph multi-agent workflow.

## Layers

- `src/twilio/` — webhook endpoint, message parsing, button and list picker payload builders
- `src/agents/` — the ten agents (orchestrator, transcription, intent, catalog, quantity, order, address, delivery, invoice, dashboard)
- `src/workflows/` — LangGraph `StateGraph` wiring and shared `FreshlineState`
- `src/services/` — Whisper, GPT-4o, catalog, invoice, and dashboard sync clients
- `src/db/` — models, SQL migrations, connection management
- `src/utils/` — logging, validation, exceptions
- `src/config/` — environment-driven settings

## LangGraph workflow

```python
workflow = StateGraph(FreshlineState)
workflow.add_node("transcription", transcription_agent)
workflow.add_node("intent", intent_agent)
workflow.add_node("catalog", catalog_agent)
workflow.add_node("quantity", quantity_agent)
workflow.add_node("order", order_agent)
workflow.add_node("address", address_agent)
workflow.add_node("delivery", delivery_agent)
workflow.add_node("invoice", invoice_agent)
workflow.add_node("dashboard", dashboard_agent)
workflow.set_entry_point("intent")
```

## Routing logic

Voice messages are transcribed first, then classified; text goes straight to
intent classification. The orchestrator routes the classified intent to the
responsible agent and maintains conversation state.
