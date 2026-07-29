# Agent 9 — Invoice + Order ID Agent

## Responsibility

Generates the order ID, calculates totals and VAT, and creates the invoice
JSON.

## Inputs

Fully confirmed `FreshlineState` (items, address, slot, payment method).

## Outputs

- Human-readable order ID
- Invoice JSON: items, subtotal, VAT (5% UAE), total
- Persisted `orders` + `order_items` rows; invoice stored in Azure Storage

## Behavior

1. Generate a unique order ID.
2. Compute subtotal from line items, apply 5% VAT, compute total.
3. Persist the order and items to Postgres.
4. Emit invoice JSON and hand off to the Dashboard Sync Agent.
