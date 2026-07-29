# Twilio Webhook Specification

## Endpoint

```
POST /freshline/whatsapp/webhook
Content-Type: application/x-www-form-urlencoded
```

Every request must pass Twilio signature validation (`X-Twilio-Signature`).

## Inbound message types

| Type | Distinguishing fields | Parsed as |
|---|---|---|
| Text | `Body` | `{type: "text", body, from}` |
| Voice note | `MediaContentType0: audio/*`, `MediaUrl0` | `{type: "voice", audio, from}` |
| Quick-reply button | `ButtonPayload` | `{type: "button", payload, from}` |
| List picker selection | `ListId` | `{type: "list_picker", payload, from}` |

## Outbound messages

- **Order summary + buttons** — Confirm / Edit / Cancel quick replies.
- **Address choice** — "Same address" / "New address" buttons.
- **Delivery slot picker** — list picker of available slots.
- **Payment method picker** — list picker (cash on delivery, card on delivery, bank transfer).
- **Order confirmation** — order ID and invoice summary.

## Button payload IDs

`confirm_order`, `edit_order`, `cancel_order`, `address_same`, `address_new`,
`slot_{n}`, `pay_{n}`.
