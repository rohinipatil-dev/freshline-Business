"""Agent 7 - Address Memory Agent.

Checks saved addresses, asks "same or new?", and validates new addresses.
"""

import re

from src.db.db_connection import get_connection

_ADDRESS_HINT_RE = re.compile(
    r"\b(?:dubai|abu\s*dhabi|sharjah|ajman|uaq|umm\s*al\s*quwain|"
    r"rak|ras\s*al\s*khaimah|fujairah|al\s*ain|jlt|jvc|marina|"
    r"business\s*bay|downtown|quoz|deira|bur\s*dubai|silicon|"
    r"street|st\b|road|rd\b|avenue|ave\b|building|bldg|tower|"
    r"villa|shop|warehouse|kitchen|cluster|block|flat|apartment|"
    r"near|opposite|behind)\b",
    re.I,
)
_ORDER_LIKE_RE = re.compile(
    r"\b\d+(?:[.,]\d+)?\s*(?:kg|kgs|g|gm|gms|grams|box|boxes|pcs|pieces|"
    r"tray|trays|pack|packs|carton|cartons|unit|units|x|times?)\b",
    re.I,
)
_PRODUCT_LIKE_RE = re.compile(
    r"\b(?:tomato|tomatoes|egg|eggs|eggplant|chilli|chili|lemon|onion|"
    r"potato|banana|apple|box|tray|carton|pack)\b",
    re.I,
)


class AddressAgent:
    """Remembers and validates customer delivery addresses."""

    def get_saved_address(self, phone: str) -> str | None:
        """Return the customer's default (or most recent) saved address."""
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT a.address_text
                FROM addresses a JOIN customers c ON a.customer_id = c.id
                WHERE c.phone = %s
                ORDER BY a.is_default DESC, a.id DESC
                LIMIT 1
                """,
                (phone,),
            ).fetchone()
        return row[0] if row else None

    def save_address(self, phone: str, address_text: str) -> None:
        """Save a new default address for the customer (upserting the customer)."""
        with get_connection() as conn:
            customer_id = conn.execute(
                """
                INSERT INTO customers (name, phone) VALUES (%s, %s)
                ON CONFLICT (phone) DO UPDATE SET phone = EXCLUDED.phone
                RETURNING id
                """,
                ("", phone),
            ).fetchone()[0]
            conn.execute(
                "UPDATE addresses SET is_default = false WHERE customer_id = %s",
                (customer_id,),
            )
            address_id = conn.execute(
                "INSERT INTO addresses (customer_id, address_text, is_default) "
                "VALUES (%s, %s, true) RETURNING id",
                (customer_id, address_text),
            ).fetchone()[0]
            conn.execute(
                "UPDATE customers SET default_address = %s WHERE id = %s",
                (address_id, customer_id),
            )

    @staticmethod
    def validate(address_text: str) -> bool:
        """Heuristic address validation that rejects obvious order text."""
        text = " ".join((address_text or "").strip().split())
        if len(text) < 10:
            return False

        words = re.findall(r"[A-Za-z]+", text)
        if len(words) < 3:
            return False

        has_hint = bool(_ADDRESS_HINT_RE.search(text))
        has_comma = "," in text
        looks_order_like = bool(_ORDER_LIKE_RE.search(text)) and bool(_PRODUCT_LIKE_RE.search(text))

        if looks_order_like and not (has_hint or has_comma):
            return False

        return has_hint or has_comma or len(words) >= 4
