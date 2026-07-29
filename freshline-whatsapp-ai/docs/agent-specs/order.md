# Agent 6 — Order Builder Agent

## Responsibility

Maintains the order state machine. Adds, edits, and removes items while
ensuring MOQ compliance.

## Inputs

Normalized items `{sku, qty, unit}` and edit/remove commands.

## Outputs

Updated `FreshlineState.order_items` and an order summary for confirmation.

## State machine

```
building → pending_confirmation → confirmed
   ↑              |
   └── edit ──────┘
```

## Behavior

- `add`: append or merge items; validate MOQ via catalog data.
- `edit`: change quantity of an existing line.
- `remove`: delete a line.
- On `confirm` intent, hand the state to Address → Delivery → Invoice.
