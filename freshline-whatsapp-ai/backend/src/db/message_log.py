"""Conversation logging: persists every inbound message and outbound reply."""

from src.db.db_connection import get_connection


def log_message(phone: str, direction: str, msg_type: str, body: str) -> None:
    """Store one message ('in' from the chef, 'out' from the AI)."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO messages (phone, direction, msg_type, body) "
            "VALUES (%s, %s, %s, %s)",
            (phone, direction, msg_type, body),
        )


def recent_messages(phone: str, limit: int = 20) -> list[dict]:
    """Return the newest messages for a phone number, oldest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT direction, msg_type, body, created_at FROM messages "
            "WHERE phone = %s ORDER BY id DESC LIMIT %s",
            (phone, limit),
        ).fetchall()
    return [
        {"direction": r[0], "msg_type": r[1], "body": r[2], "created_at": r[3]}
        for r in reversed(rows)
    ]
