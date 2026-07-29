"""Persistence for per-chef conversation state (draft orders)."""

import json

from src.db.db_connection import get_connection
from src.workflows.state import FreshlineState


class StateStore:
    """Loads and saves FreshlineState keyed by WhatsApp number."""

    def load(self, phone: str) -> FreshlineState:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT state FROM conversation_state WHERE phone = %s", (phone,)
            ).fetchone()
        if row is None:
            return FreshlineState()
        return FreshlineState.from_dict(row[0])

    def save(self, phone: str, state: FreshlineState) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO conversation_state (phone, state, updated_at)
                VALUES (%s, %s, now())
                ON CONFLICT (phone)
                DO UPDATE SET state = EXCLUDED.state, updated_at = now()
                """,
                (phone, json.dumps(state.to_dict())),
            )

    def clear(self, phone: str) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM conversation_state WHERE phone = %s", (phone,))
