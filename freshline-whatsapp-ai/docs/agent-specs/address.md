# Agent 7 — Address Memory Agent

## Responsibility

Checks saved addresses, asks "same or new?", and validates new addresses.

## Inputs

Customer ID and, when provided, new address text.

## Outputs

Confirmed delivery address written to `FreshlineState.address`.

## Behavior

1. Look up the customer's saved/default address.
2. If one exists, send "Same address / New address" buttons.
3. If new, validate the address text and echo it back for confirmation.
4. Optionally save the new address as default.

## Failure handling

Invalid addresses trigger a re-prompt; repeated failures escalate to staff.
