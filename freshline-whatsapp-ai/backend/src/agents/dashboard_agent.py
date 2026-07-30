"""Agent 10 - Dashboard Sync Agent.

Pushes order details to Azure Functions (order-sync / invoice-generator).
Never blocks the chef WhatsApp confirmation path.
"""

from __future__ import annotations

import logging
import threading
from typing import Any

from src.services.dashboard_sync_service import DashboardSyncService

logger = logging.getLogger(__name__)


class DashboardAgent:
    """Synchronizes finalized orders with Azure Functions / dashboard hooks."""

    def __init__(self, sync: DashboardSyncService | None = None):
        self.sync = sync or DashboardSyncService()

    def push_order(self, order: dict) -> dict[str, Any]:
        """Push a finalized order (synchronous). Prefer push_order_async in live path."""
        try:
            return self.sync.push_order(order)
        except Exception:
            logger.exception("Dashboard push_order failed for %s", order.get("order_id"))
            return {"ok": False, "error": "push_order failed"}

    def push_order_async(self, order: dict) -> None:
        """Fire-and-forget push so WhatsApp confirmation stays fast."""
        thread = threading.Thread(
            target=self.push_order,
            args=(order,),
            name=f"order-sync-{order.get('order_id', 'unknown')}",
            daemon=True,
        )
        thread.start()

    def push_conversation(self, customer_id: int, messages: list):
        return self.sync.push_conversation(customer_id, messages)

    def update_status(self, order_id: str, status: str):
        return self.sync.update_status(order_id, status)
