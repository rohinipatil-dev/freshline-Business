"""Tests for the dashboard REST API."""

import pytest
from fastapi.testclient import TestClient

from src.config.settings import get_settings
from src.db.db_connection import get_connection
from src.main import app

client = TestClient(app)

API_KEY = "test-dashboard-key"
PHONE = "whatsapp:+971500001111"


@pytest.fixture(autouse=True)
def configure_api_key(monkeypatch):
    monkeypatch.setenv("DASHBOARD_API_KEY", API_KEY)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture()
def seeded_order():
    with get_connection() as conn:
        cust = conn.execute(
            """
            INSERT INTO customers (name, phone) VALUES (%s, %s)
            ON CONFLICT (phone) DO UPDATE SET name = EXCLUDED.name
            RETURNING id
            """,
            ("Test Kitchen", PHONE),
        ).fetchone()[0]
        # Clean prior test orders for this customer.
        conn.execute(
            "DELETE FROM order_items WHERE order_id IN "
            "(SELECT id FROM orders WHERE customer_id = %s)",
            (cust,),
        )
        conn.execute("DELETE FROM orders WHERE customer_id = %s", (cust,))
        conn.execute("DELETE FROM messages WHERE phone = %s", (PHONE,))

        order_pk = conn.execute(
            """
            INSERT INTO orders
                (customer_id, order_id, status, delivery_slot, payment_method,
                 total, vat, delivery_address)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                cust,
                "FL-TEST-DASH-001",
                "confirmed",
                "Sat 25 Jul, 9 AM - 12 PM",
                "Cash on delivery",
                50.00,
                2.38,
                "Kitchen 1, Al Quoz, Dubai",
            ),
        ).fetchone()[0]
        conn.execute(
            "INSERT INTO order_items (order_id, sku, name, qty, price) "
            "VALUES (%s, %s, %s, %s, %s)",
            (order_pk, "TEST-TOM-001", "Zz-Test Tomatoes 5kg Box", 2, 25.00),
        )
        conn.execute(
            "INSERT INTO messages (phone, direction, msg_type, body) VALUES "
            "(%s, 'in', 'text', '2 boxes tomatoes'), "
            "(%s, 'out', 'reply', 'Added to your order')",
            (PHONE, PHONE),
        )
    yield "FL-TEST-DASH-001"
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM order_items WHERE order_id IN "
            "(SELECT id FROM orders WHERE order_id = %s)",
            ("FL-TEST-DASH-001",),
        )
        conn.execute("DELETE FROM orders WHERE order_id = %s", ("FL-TEST-DASH-001",))
        conn.execute("DELETE FROM messages WHERE phone = %s", (PHONE,))


def _headers():
    return {"X-API-Key": API_KEY}


def test_orders_require_api_key():
    assert client.get("/api/orders").status_code == 401


def test_list_and_get_order(seeded_order):
    resp = client.get("/api/orders", headers=_headers())
    assert resp.status_code == 200
    orders = resp.json()["orders"]
    assert any(o["order_id"] == seeded_order for o in orders)

    detail = client.get(f"/api/orders/{seeded_order}", headers=_headers())
    assert detail.status_code == 200
    body = detail.json()
    assert body["status"] == "confirmed"
    assert len(body["items"]) == 1
    assert body["items"][0]["name"] == "Zz-Test Tomatoes 5kg Box"


def test_update_status(seeded_order):
    resp = client.post(
        f"/api/orders/{seeded_order}/status",
        headers=_headers(),
        json={"status": "preparing"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "preparing"

    bad = client.post(
        f"/api/orders/{seeded_order}/status",
        headers=_headers(),
        json={"status": "shipped_by_drone"},
    )
    assert bad.status_code == 400


def test_conversations(seeded_order):
    listing = client.get("/api/conversations", headers=_headers())
    assert listing.status_code == 200
    phones = [c["phone"] for c in listing.json()["conversations"]]
    assert PHONE in phones

    thread = client.get(f"/api/conversations/{PHONE}", headers=_headers())
    assert thread.status_code == 200
    msgs = thread.json()["messages"]
    assert len(msgs) >= 2
    assert msgs[0]["direction"] == "in"
