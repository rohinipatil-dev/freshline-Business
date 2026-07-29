# TESTING

## Strategy

Tests mirror the backend layout under `backend/tests/`:

- `test_agents/` — unit tests per agent with mocked services
- `test_workflows/` — LangGraph graph wiring and state transitions
- `test_twilio/` — webhook parsing, button and list picker payloads
- `test_services/` — Whisper, OpenAI, catalog, invoice, dashboard sync clients (mocked externals)

## Key scenarios

1. Voice order happy path: audio → transcription → intent → catalog → order → confirmation buttons.
2. MOQ violation triggers substitution suggestion instead of silently accepting.
3. Ambiguous product mention returns candidate list, never a guessed SKU.
4. "Same or new?" address flow, including invalid new address.
5. Delivery slot and payment selection via list picker payloads.
6. Invoice math: subtotal, 5% VAT, total.
7. Dashboard sync retries on transient failure.

## Test data & mocking

- Catalog tests use a small fixture subset of the real catalog (SKU, name, MOQ, price).
- Whisper and GPT-4o calls are fully mocked; no live API calls in CI.
- Twilio payloads use JSON fixtures for buttons, list pickers, and media messages.
- Azure Functions are mocked at the HTTP layer; retries are simulated.
- Order state machine tests use deterministic FreshlineState snapshots.

## Running

```bash
cd backend
pytest tests/
```

CI runs the full suite on every pull request (see `.github/workflows/ci.yaml`).
