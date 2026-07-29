# Agent 4 — Catalog Matching Agent

## Responsibility

Vector search over the Freshline catalog, SKU lookup, MOQ validation, and
substitution suggestions.

## Inputs

Product mention text from the Intent Agent (e.g. "tomatoes", "chicken breast").

## Outputs

Matched catalog SKU(s) with name, price, and MOQ — or substitution
suggestions when no exact match exists.

## Behavior

1. Vector search over the catalog table.
2. Exact SKU lookup when the chef gives a code.
3. Validate requested quantity against MOQ; suggest compliant alternatives.
4. Never invent SKUs — every match must exist in the catalog table.
