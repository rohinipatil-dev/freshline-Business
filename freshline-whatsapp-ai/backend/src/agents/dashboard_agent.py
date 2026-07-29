"""Agent 10 - Dashboard Sync Agent.

Pushes order details and conversation logs to the Freshline Dashboard,
and updates order status.
"""

from src.services.dashboard_sync_service import DashboardSyncService


class DashboardAgent:
    """Synchronizes orders and conversations with the dashboard."""

    def __init__(self):
        self.sync = DashboardSyncService()

    def push_order(self, order: dict):
        """Push a finalized order to the dashboard."""
        raise NotImplementedError

    def push_conversation(self, customer_id: int, messages: list):
        """Push conversation logs for a customer."""
        raise NotImplementedError

    def update_status(self, order_id: str, status: str):
        """Update the order status shown on the dashboard."""
        raise NotImplementedError
