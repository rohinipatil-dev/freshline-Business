# Freshline Backend

FastAPI backend for the Freshline WhatsApp AI Ordering System. Chefs place
orders over WhatsApp (text or voice); a LangGraph multi-agent workflow
transcribes, classifies, matches SKUs, builds the order, and syncs to the
Freshline Dashboard.

## Architecture

Chef → WhatsApp → Twilio → Backend → LangGraph Agents → Azure Postgres → Dashboard

Agents (see `src/agents/`):

1. **Orchestrator** — entry point, routes messages, maintains conversation state
2. **Transcription** — Azure OpenAI Whisper for voice notes
3. **Intent** — GPT-4o intent classification
4. **Catalog** — vector search + SKU lookup + MOQ validation
5. **Quantity** — normalizes boxes/cartons/trays/kg/packs into SKU units
6. **Order** — order state machine (add/edit/remove)
7. **Address** — saved address memory and validation
8. **Delivery** — delivery slot + payment method list pickers
9. **Invoice** — order ID, totals, VAT, invoice JSON
10. **Dashboard** — pushes orders, conversations, and status updates

## Local development

```bash
pip install -r requirements.txt
cp src/config/env.example .env   # fill in credentials
uvicorn src.main:app --reload
```

## Docker

```bash
docker build -t freshline-backend .
docker run -p 8000:8000 --env-file .env freshline-backend
```

## Tests

```bash
pytest tests/
```
