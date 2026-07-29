# Agent 10 — Dashboard Sync Agent

## Responsibility

Pushes order details and conversation logs to the Freshline Dashboard, and
updates order status.

## Inputs

Finalized orders (from the Invoice Agent), conversation transcripts, and
status change events.

## Outputs

Dashboard API calls: order records, conversation logs, status updates.

## Behavior

1. Push each finalized order to the dashboard (order-sync Azure Function).
2. Push conversation logs per customer for the Conversations page.
3. Propagate status updates (preparing, out for delivery, delivered).
4. Retry transient failures asynchronously — sync issues never block the chef's WhatsApp confirmation.
