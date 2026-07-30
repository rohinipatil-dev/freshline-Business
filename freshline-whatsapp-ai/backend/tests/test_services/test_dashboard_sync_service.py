"""Unit tests for DashboardSyncService HTTP hooks."""

from unittest.mock import MagicMock, patch

import pytest

from src.services.dashboard_sync_service import DashboardSyncService
from src.utils.exceptions import DashboardSyncError


def _settings(**overrides):
    base = {
        "order_sync_url": "",
        "invoice_generator_url": "",
        "azure_function_key": "test-key",
        "dashboard_api_key": "dash-key",
    }
    base.update(overrides)
    return MagicMock(**base)


def test_push_order_skipped_when_unconfigured():
    with patch(
        "src.services.dashboard_sync_service.get_settings",
        return_value=_settings(),
    ):
        svc = DashboardSyncService()
        result = svc.push_order({"order_id": "FL-1"})
    assert result["ok"] is True
    assert result["skipped"] is True


def test_push_order_calls_order_sync():
    fake_response = MagicMock(status_code=200)
    fake_response.json.return_value = {"ok": True, "order_id": "FL-1"}
    fake_client = MagicMock()
    fake_client.__enter__.return_value = fake_client
    fake_client.post.return_value = fake_response

    with patch(
        "src.services.dashboard_sync_service.get_settings",
        return_value=_settings(order_sync_url="https://fn.example/api/order-sync"),
    ), patch("src.services.dashboard_sync_service.httpx.Client", return_value=fake_client):
        svc = DashboardSyncService()
        result = svc.push_order({"order_id": "FL-1", "total": 10})

    assert result["ok"] is True
    assert result["order_sync"]["ok"] is True
    fake_client.post.assert_called_once()
    args, kwargs = fake_client.post.call_args
    assert args[0] == "https://fn.example/api/order-sync"
    assert kwargs["headers"]["x-api-key"] == "test-key"


def test_push_order_prefers_order_sync_over_invoice_generator():
    fake_response = MagicMock(status_code=200)
    fake_response.json.return_value = {"ok": True}
    fake_client = MagicMock()
    fake_client.__enter__.return_value = fake_client
    fake_client.post.return_value = fake_response

    with patch(
        "src.services.dashboard_sync_service.get_settings",
        return_value=_settings(
            order_sync_url="https://fn.example/api/order-sync",
            invoice_generator_url="https://fn.example/api/invoice-generator",
        ),
    ), patch("src.services.dashboard_sync_service.httpx.Client", return_value=fake_client):
        svc = DashboardSyncService()
        result = svc.push_order({"order_id": "FL-1"})

    assert "order_sync" in result
    assert "invoice_generator" not in result
    assert fake_client.post.call_count == 1


def test_push_order_records_http_failure_without_raising():
    fake_response = MagicMock(status_code=500, text="boom")
    fake_client = MagicMock()
    fake_client.__enter__.return_value = fake_client
    fake_client.post.return_value = fake_response

    with patch(
        "src.services.dashboard_sync_service.get_settings",
        return_value=_settings(order_sync_url="https://fn.example/api/order-sync"),
    ), patch("src.services.dashboard_sync_service.httpx.Client", return_value=fake_client):
        svc = DashboardSyncService()
        result = svc.push_order({"order_id": "FL-1"})

    assert result["ok"] is False
    assert "order-sync" in result["errors"][0]


def test_dashboard_agent_async_starts_thread():
    from src.agents.dashboard_agent import DashboardAgent

    sync = MagicMock()
    agent = DashboardAgent(sync=sync)
    agent.push_order_async({"order_id": "FL-9"})
    # Give the daemon thread a moment.
    import time

    time.sleep(0.05)
    sync.push_order.assert_called_once_with({"order_id": "FL-9"})
