# Agent 5 — Quantity Normalization Agent

## Responsibility

Converts chef language into SKU units. Handles boxes, cartons, trays, kg,
and packs.

## Inputs

Raw quantity phrase (e.g. "two trays", "5 kilo", "a carton") plus the matched
SKU and its unit definition.

## Outputs

Normalized `{sku, qty, unit}` in canonical SKU units.

## Behavior

1. Parse numerals and number words.
2. Map container words (box, carton, tray, pack) to the SKU's unit size.
3. Convert weights (kg) where the SKU is weight-based.
4. Reject non-positive or nonsensical quantities and ask the chef to clarify.
