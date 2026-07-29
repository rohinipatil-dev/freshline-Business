# SPEC — Freshline WhatsApp AI Ordering System

## Goal

Let restaurant chefs place Freshline supply orders entirely over WhatsApp,
using voice notes or text, with AI handling transcription, product matching,
order building, address, delivery slot, payment, and invoicing.

## Functional requirements

1. Accept WhatsApp text, voice notes, quick-reply buttons, and list picker selections via Twilio.
2. Transcribe voice notes with Azure OpenAI Whisper (noise reduction, chef accent normalization).
3. Classify intents with GPT-4o: add, edit, remove, confirm, address, delivery slot, payment, order status.
4. Match free-form product mentions to catalog SKUs via vector search; enforce MOQ; suggest substitutions.
5. Normalize quantities (boxes, cartons, trays, kg, packs) into SKU units.
6. Maintain an order state machine supporting add/edit/remove before confirmation.
7. Remember saved addresses and ask "same or new?"; validate new addresses.
8. Offer delivery slots and payment methods via WhatsApp list pickers.
9. Generate order ID, totals, and 5% UAE VAT; produce invoice JSON stored in Azure Storage.
10. Sync orders, conversation logs, and status updates to the Freshline Dashboard.

## Non-functional requirements

- UAE data residency; encrypted storage; role-based access; secure webhooks.
- Backend on Azure Container Apps; database on Azure Postgres.

## Verification criteria

The system is considered correct when:

- Voice notes consistently transcribe into actionable text.
- Intents are classified with high accuracy (≥ 95% for common intents).
- Catalog matches return the correct SKU for typical chef phrasing.
- Order state transitions follow the defined state machine without skipping steps.
- Every order requires explicit chef confirmation before submission.
- Delivery slot and payment selections are captured via WhatsApp list pickers.
- Invoice JSON is generated and stored reliably.
- Dashboard reflects real-time order status and conversation logs.

## Testing scope

- Unit tests for all agents (transcription, intent, catalog, quantity, order, address, delivery, invoice).
- Integration tests for multi-turn order flows.
- Twilio webhook tests for message parsing and button/list picker handling.
- Database tests for migrations and schema integrity.
- End-to-end tests for full chef → AI → dashboard workflow.
