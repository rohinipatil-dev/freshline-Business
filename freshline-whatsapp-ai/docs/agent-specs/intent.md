# Agent 3 — Intent Classification Agent

## Responsibility

Extracts intents using GPT-4o.

## Supported intents

`add`, `edit`, `remove`, `confirm`, `address`, `delivery_slot`, `payment`,
`order_status`.

## Inputs

Chef message text (typed or transcribed).

## Outputs

One intent label plus extracted entities (product mentions, quantities).

## Behavior

Classification is restricted to the supported set; unrecognized input routes
to a human. The agent never mutates the order itself.
