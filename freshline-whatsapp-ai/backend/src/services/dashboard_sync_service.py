"""Pushes finalized orders to Azure Functions (order-sync + invoice-generator).

Failures are logged and never raised to the WhatsApp confirmation path.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from src.config.settings import get_settings
from src.utils.exceptions import DashboardSyncError

logger = logging.getLogger(__name__)


class DashboardSyncService:
    """HTTP client for post-confirm Azure Function hooks."""

    def __init__(self, timeout: float = 8.0):
        self.settings = get_settings()
        self.timeout = timeout

    @property
    def configured(self) -> bool:
        return bool(self.settings.order_sync_url or self.settings.invoice_generator_url)

    def push_order(self, order: dict) -> dict[str, Any]:
        """POST a finalized order to order-sync and/or invoice-generator."""
        if not self.configured:
            logger.info("Dashboard sync skipped (ORDER_SYNC_URL / INVOICE_GENERATOR_URL unset)")
            return {"ok": True, "skipped": True}

        results: dict[str, Any] = {"ok": True, "skipped": False}
        errors: list[str] = []

        if self.settings.order_sync_url:
            try:
                results["order_sync"] = self._post(self.settings.order_sync_url, order)
            except DashboardSyncError as exc:
                errors.append(f"order-sync: {exc}")
                results["order_sync"] = {"ok": False, "error": str(exc)}
        elif self.settings.invoice_generator_url:
            # order-sync already stores the invoice; only call invoice-generator
            # when it is the sole configured hook (e.g. regenerating an invoice).
            try:
                results["invoice_generator"] = self._post(
                    self.settings.invoice_generator_url, order
                )
            except DashboardSyncError as exc:
                errors.append(f"invoice-generator: {exc}")
                results["invoice_generator"] = {"ok": False, "error": str(exc)}

        if errors:
            results["ok"] = False
            results["errors"] = errors
            logger.warning("Dashboard sync partial failure: %s", "; ".join(errors))
        return results

    def push_conversation(self, customer_id: int, messages: list):
        """POST conversation logs — not yet implemented for Functions."""
        logger.info("push_conversation skipped (not implemented) customer_id=%s", customer_id)
        return {"ok": True, "skipped": True}

    def update_status(self, order_id: str, status: str):
        """POST an order status update — dashboard already writes via backend API."""
        logger.info("update_status skipped (dashboard API owns status) order_id=%s", order_id)
        return {"ok": True, "skipped": True}

    def _post(self, url: str, payload: dict) -> dict:
        headers = {"Content-Type": "application/json"}
        key = self.settings.azure_function_key or self.settings.dashboard_api_key
        if key:
            headers["x-api-key"] = key
            headers["x-functions-key"] = key

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload, headers=headers)
        except httpx.HTTPError as exc:
            raise DashboardSyncError(f"HTTP error calling {url}: {exc}") from exc

        if response.status_code >= 400:
            raise DashboardSyncError(
                f"{url} returned {response.status_code}: {response.text[:300]}"
            )

        try:
            data = response.json()
        except ValueError:
            data = {"ok": True, "raw": response.text[:300]}
        return data if isinstance(data, dict) else {"ok": True, "data": data}
