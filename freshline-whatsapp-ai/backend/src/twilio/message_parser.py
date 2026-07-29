"""Normalizes raw Twilio webhook payloads into internal message objects."""


def parse_message(payload: dict) -> dict:
    """Convert a raw Twilio form payload into {type, body, audio, from, ...}.

    Message types: "text", "voice", "button", "list_picker".
    """
    if payload.get("MediaContentType0", "").startswith("audio"):
        return {
            "type": "voice",
            "audio": payload.get("MediaUrl0"),
            "from": payload.get("From"),
        }
    if payload.get("ButtonPayload"):
        return {
            "type": "button",
            "payload": payload["ButtonPayload"],
            "from": payload.get("From"),
        }
    if payload.get("ListId"):
        return {
            "type": "list_picker",
            "payload": payload["ListId"],
            "from": payload.get("From"),
        }
    return {
        "type": "text",
        "body": payload.get("Body", ""),
        "from": payload.get("From"),
    }
