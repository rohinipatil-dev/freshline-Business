"""Pushes orders, conversations, and status updates to the Freshline Dashboard."""

from src.config.settings import get_settings


class DashboardSyncService:
    """HTTP client for the dashboard sync API."""

    def __init__(self):
        self.settings = get_settings()

    def push_order(self, order: dict):
        """POST a finalized order to the dashboard API."""
        raise NotImplementedError

    def push_conversation(self, customer_id: int, messages: list):
        """POST conversation logs to the dashboard API."""
        raise NotImplementedError

    def update_status(self, order_id: str, status: str):
        """POST an order status update to the dashboard API."""
        raise NotImplementedError
