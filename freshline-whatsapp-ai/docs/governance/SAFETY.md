# SAFETY

## Data protection

- UAE data residency for all customer and order data.
- Encrypted storage at rest (Azure Postgres, Azure Storage) and TLS in transit.
- Role-based access control on the dashboard.
- Twilio webhook signature validation on every inbound request.

## AI safety

- Intent classification is restricted to the supported intent set; anything else routes to a human.
- The Catalog Agent never invents SKUs — matches must come from the catalog table.
- No order is finalized without explicit chef confirmation (button press).
- Transcriptions are echoed back to the chef before order mutation so errors are caught early.
- Conversation logs are synced to the dashboard for full auditability.

## Workflow safety

- Agents may not skip required steps: intent → catalog → quantity → order → confirmation → delivery slot → invoice.
- Delivery slot and payment selection must come from WhatsApp list pickers, not free-form text.
- Address changes require explicit chef confirmation.
- Any ambiguity in chef intent triggers a clarification message, not an automatic action.
- Failed Azure Function calls (invoice, sync, validation) must retry asynchronously without blocking the chef.

## Operational safety

- Secrets only via environment variables / Azure Key Vault; never in the repository.
- Dashboard sync failures never block order confirmation to the chef; they are retried asynchronously.
