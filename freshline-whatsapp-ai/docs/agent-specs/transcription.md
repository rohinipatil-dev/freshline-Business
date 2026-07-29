# Agent 2 — Voice Transcription Agent

## Responsibility

Whisper transcription with noise reduction and chef accent normalization.

## Inputs

Twilio media URL for a WhatsApp voice note.

## Outputs

Normalized transcript text.

## Behavior

1. Download the audio from Twilio.
2. Apply noise reduction.
3. Transcribe via Azure OpenAI Whisper.
4. Normalize chef accents / kitchen shorthand into clean text.

## Failure handling

Repeated transcription failures escalate to a human via the dashboard
(see `docs/governance/HUMAN_IN_LOOP.md`).
