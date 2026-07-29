# Agent 1 — WhatsApp Orchestrator Agent

## Responsibility

Entry point for all WhatsApp messages. Routes tasks to sub-agents, maintains
conversation state, and renders buttons and list pickers.

## Inputs

Parsed Twilio messages: `{type: text|voice|button|list_picker, ...}`.

## Outputs

Outbound WhatsApp responses (text, quick-reply buttons, list pickers).

## Behavior

1. Voice messages are sent to the Transcription Agent first.
2. Text (or transcript) goes to the Intent Agent.
3. The classified intent is routed to the responsible agent via the LangGraph workflow.
4. Conversation state (`FreshlineState`) is loaded and persisted per chef.

## Boundaries

Owns routing and rendering only — no catalog, order, or invoice logic.
