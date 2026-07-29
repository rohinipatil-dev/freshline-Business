# AGENTS

Governance rules for AI agents (human-assisting and system agents) working on
this repository.

## System agents

The runtime consists of ten LangGraph agents. Their responsibilities and
boundaries are defined in `docs/architecture/agent-boundaries.md` and the
per-agent specs in `docs/agent-specs/`. Any change to an agent's scope
requires updating its spec first.

## Rules for contributors and coding agents

- Keep one responsibility per agent; add a new agent rather than overloading an existing one.
- All cross-agent data passes through `FreshlineState` — no hidden side channels.
- Schema changes go through numbered SQL migrations in `backend/src/db/migrations/`.
- Never commit secrets; use `backend/src/config/env.example` as the template.
- All order-mutating flows must end with explicit chef confirmation (see `HUMAN_IN_LOOP.md`).
- Tests live under `backend/tests/`, mirroring the source layout.
