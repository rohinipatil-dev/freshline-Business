# Freshline Azure Functions — order-sync + invoice-generator

## Functions

| Function | Method | Path | Purpose |
|---|---|---|---|
| `order-sync` | POST | `/api/order-sync` | Post-confirm hook: store invoice JSON + sync receipt |
| `invoice-generator` | POST | `/api/invoice-generator` | Store invoice JSON only (for regeneration / direct use) |

Auth: header `x-api-key` must match `FUNCTION_API_KEY` (or `DASHBOARD_API_KEY`).

## Payload

```json
{
  "order_id": "FL-20260729-1234",
  "phone": "whatsapp:+9715...",
  "status": "confirmed",
  "items": [{"sku": "...", "name": "...", "qty": 2, "price": 3.95}],
  "subtotal": 7.52,
  "vat": 0.38,
  "total": 7.90,
  "delivery_slot": "Tomorrow 6–9 AM",
  "payment_method": "Cash on delivery",
  "delivery_address": "Kitchen 4, Al Quoz, Dubai"
}
```

## Local

```powershell
cd azure-functions
func start
```

## Deploy

Requires [Azure Functions Core Tools](https://aka.ms/azfunc-get-started) (`func`).

```powershell
cd azure-functions
.\scripts\Deploy-Functions.ps1
```

This runs `func azure functionapp publish ... --python --build remote` (zip-only deploy leaves functions undiscovered on Linux Consumption).

Then set on the backend Container App:

- `ORDER_SYNC_URL=https://<app>.azurewebsites.net/api/order-sync`
- `INVOICE_GENERATOR_URL=https://<app>.azurewebsites.net/api/invoice-generator`
- `AZURE_FUNCTION_KEY=<same as FUNCTION_API_KEY>`
