# Architecture Trade-offs

## LangGraph multi-agent vs. single monolithic prompt

**Chosen:** LangGraph multi-agent.
Smaller, testable agents with clear boundaries; the trade-off is more moving
parts and inter-agent state management.

## Twilio WhatsApp API vs. WhatsApp Cloud API

**Chosen:** Twilio.
Faster setup, Conversations API, subaccount isolation for Freshline; the
trade-off is per-message cost.

## Azure Container Apps vs. AKS

**Chosen:** Container Apps.
Simpler operations and scale-to-zero; the trade-off is less low-level control
than full Kubernetes.

## Azure Postgres vs. Supabase-only

**Chosen:** Azure Postgres as the system of record (UAE data residency), with
Supabase/Postgres serving the dashboard. Trade-off: a sync path (Dashboard
Sync Agent + Azure Functions) is required.

## Whisper transcription vs. WhatsApp-native transcripts

**Chosen:** Azure OpenAI Whisper — needed for noise reduction and chef accent
normalization; the trade-off is added latency on voice orders.
