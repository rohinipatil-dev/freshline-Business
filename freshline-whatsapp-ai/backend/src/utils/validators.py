"""Input validators for phone numbers, quantities, and addresses."""

import re

PHONE_RE = re.compile(r"^\+?[0-9]{7,15}$")


def is_valid_phone(phone: str) -> bool:
    """Validate an E.164-style phone number."""
    return bool(PHONE_RE.match(phone))


def is_valid_quantity(qty: float) -> bool:
    """Quantities must be positive."""
    return qty > 0


def is_valid_address(address_text: str) -> bool:
    """Basic sanity check for a delivery address."""
    return len(address_text.strip()) >= 10
