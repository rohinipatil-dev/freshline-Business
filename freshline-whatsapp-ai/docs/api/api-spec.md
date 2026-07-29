# Backend API Specification

## Health

```
GET /health → {"status": "ok"}
```

## Twilio webhook

```
POST /freshline/whatsapp/webhook
```

Receives all inbound WhatsApp events (text, voice, buttons, list pickers).
See `twilio-webhook-spec.md` for the payload contract.

## Internal order endpoints (consumed by Azure Functions and the dashboard)

```
GET  /orders                     — list orders
GET  /orders/{id}                — order detail (items, address, slot, invoice)
POST /orders/{id}/status         — update order status
GET  /customers/{id}             — customer profile
GET  /conversations/{customer_id} — conversation history
POST /address                    — create/validate an address
```

All endpoints require an API key header (`X-API-Key`) except the Twilio
webhook, which is authenticated via Twilio signature validation.
