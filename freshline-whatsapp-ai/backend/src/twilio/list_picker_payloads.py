"""Builders for Twilio WhatsApp list picker payloads."""


def delivery_slot_picker(slots: list) -> dict:
    """List picker offering available delivery slots."""
    return {
        "body": "Please choose a delivery slot",
        "button": "View slots",
        "items": [{"id": f"slot_{i}", "item": slot} for i, slot in enumerate(slots)],
    }


def payment_method_picker() -> dict:
    """List picker offering payment methods."""
    methods = ["Cash on delivery", "Card on delivery", "Bank transfer"]
    return {
        "body": "How would you like to pay?",
        "button": "Payment options",
        "items": [{"id": f"pay_{i}", "item": m} for i, m in enumerate(methods)],
    }
