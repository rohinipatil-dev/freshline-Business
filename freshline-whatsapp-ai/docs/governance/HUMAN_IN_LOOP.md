# HUMAN IN THE LOOP

## Chef confirmation points

The AI never finalizes anything unilaterally. The chef explicitly confirms:

1. **Order contents** — Confirm / Edit / Cancel buttons after the order summary.
2. **Delivery address** — "Same or new?" buttons; new addresses are validated and echoed back.
3. **Delivery slot** — chosen from a list picker, never auto-assigned.
4. **Payment method** — chosen from a list picker.

## Freshline staff escalation

- Unrecognized intents or repeated transcription failures hand the conversation to a human via the dashboard Conversations page.
- MOQ conflicts that the chef rejects are flagged for staff follow-up.
- Post-confirmation changes (cancellations, edits) are handled by staff through the dashboard, not by agents.

## When agents must NOT act

Agents must not proceed automatically when:

- The chef expresses uncertainty (“not sure”, “maybe”, “check again”).
- The catalog match confidence is low.
- The chef mentions items not in the catalog.
- The delivery slot is unavailable or ambiguous.
- The payment method is unclear or missing.
- The chef requests to speak to a human.

In these cases, the Orchestrator Agent routes the conversation to Freshline staff.

## Auditability

Every conversation and order state change is synced to the dashboard so staff
can review exactly what the AI did and why.
