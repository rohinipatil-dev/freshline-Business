# Agent 8 — Delivery Slot Agent

## Responsibility

Sends the WhatsApp list picker, handles delivery slot selection, and handles
payment method selection.

## Inputs

Confirmed order + address; list picker selections from the chef.

## Outputs

`FreshlineState.delivery_slot` and `FreshlineState.payment_method`.

## Behavior

1. Fetch available slots (delivery-slot-checker Azure Function).
2. Send a WhatsApp list picker of slots.
3. Persist the chosen slot.
4. Send the payment method list picker (cash on delivery, card on delivery, bank transfer).
5. Persist the chosen payment method, then hand off to the Invoice Agent.
