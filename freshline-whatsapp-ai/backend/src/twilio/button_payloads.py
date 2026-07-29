"""Builders for Twilio WhatsApp quick-reply button payloads."""


def confirm_order_buttons(order_summary: str) -> dict:
    """Buttons shown after the order is built: Confirm / Edit / Cancel."""
    return {
        "body": order_summary,
        "buttons": [
            {"id": "confirm_order", "title": "Confirm"},
            {"id": "edit_order", "title": "Edit"},
            {"id": "cancel_order", "title": "Cancel"},
        ],
    }


def address_choice_buttons(saved_address: str) -> dict:
    """Buttons asking the chef 'same or new?' for the delivery address."""
    return {
        "body": f"Deliver to your saved address?\n{saved_address}",
        "buttons": [
            {"id": "address_same", "title": "Same address"},
            {"id": "address_new", "title": "New address"},
        ],
    }
