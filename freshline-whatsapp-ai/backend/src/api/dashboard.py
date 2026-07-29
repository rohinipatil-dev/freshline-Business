"""Dashboard REST API for Freshline ops staff.

Auth: every request must include header X-API-Key matching DASHBOARD_API_KEY.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from src.config.settings import get_settings
from src.db.db_connection import get_connection

router = APIRouter(prefix="/api", tags=["dashboard"])

ALLOWED_STATUSES = (
    "confirmed",
    "preparing",
    "out_for_delivery",
    "delivered",
    "cancelled",
)


def require_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    expected = get_settings().dashboard_api_key
    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Dashboard API key is not configured on the server",
        )
    if not x_api_key or x_api_key != expected:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


class StatusUpdate(BaseModel):
    status: str = Field(..., description="New order status")


def _order_row_to_dict(row) -> dict:
    return {
        "id": row[0],
        "order_id": row[1],
        "status": row[2],
        "delivery_slot": row[3],
        "payment_method": row[4],
        "total": float(row[5]) if row[5] is not None else 0.0,
        "vat": float(row[6]) if row[6] is not None else 0.0,
        "delivery_address": row[7],
        "customer_id": row[8],
        "customer_name": row[9] or "",
        "customer_phone": row[10],
    }


@router.get("/orders", dependencies=[Depends(require_api_key)])
def list_orders(status: str | None = None, limit: int = 50) -> dict:
    """List recent orders, newest first."""
    limit = max(1, min(limit, 200))
    params: list = []
    where = ""
    if status:
        where = "WHERE o.status = %s"
        params.append(status)
    params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(
            f"""
            SELECT o.id, o.order_id, o.status, o.delivery_slot, o.payment_method,
                   o.total, o.vat, o.delivery_address,
                   c.id, c.name, c.phone
            FROM orders o
            JOIN customers c ON c.id = o.customer_id
            {where}
            ORDER BY o.id DESC
            LIMIT %s
            """,
            params,
        ).fetchall()

    return {"orders": [_order_row_to_dict(r) for r in rows]}


@router.get("/orders/{order_id}", dependencies=[Depends(require_api_key)])
def get_order(order_id: str) -> dict:
    """Order detail by human-readable order_id (e.g. FL-20260724-1234)."""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT o.id, o.order_id, o.status, o.delivery_slot, o.payment_method,
                   o.total, o.vat, o.delivery_address,
                   c.id, c.name, c.phone
            FROM orders o
            JOIN customers c ON c.id = o.customer_id
            WHERE o.order_id = %s
            """,
            (order_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Order not found")

        items = conn.execute(
            "SELECT sku, name, qty, price FROM order_items WHERE order_id = %s ORDER BY id",
            (row[0],),
        ).fetchall()

    order = _order_row_to_dict(row)
    order["items"] = [
        {
            "sku": i[0],
            "name": i[1],
            "qty": float(i[2]),
            "price": float(i[3]),
            "line_total": round(float(i[2]) * float(i[3]), 2),
        }
        for i in items
    ]
    order["allowed_statuses"] = list(ALLOWED_STATUSES)
    return order


@router.post("/orders/{order_id}/status", dependencies=[Depends(require_api_key)])
def update_order_status(order_id: str, body: StatusUpdate) -> dict:
    """Update an order's fulfillment status."""
    status = body.status.strip().lower()
    if status not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Allowed: {', '.join(ALLOWED_STATUSES)}",
        )

    with get_connection() as conn:
        row = conn.execute(
            "UPDATE orders SET status = %s WHERE order_id = %s RETURNING order_id, status",
            (status, order_id),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Order not found")

    return {"order_id": row[0], "status": row[1]}


@router.get("/conversations", dependencies=[Depends(require_api_key)])
def list_conversations(limit: int = 50) -> dict:
    """List chef conversations (by phone), most recently active first."""
    limit = max(1, min(limit, 200))
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT m.phone,
                   max(m.id) AS last_id,
                   max(m.created_at) AS last_at,
                   count(*) AS message_count,
                   (
                       SELECT body FROM messages m2
                       WHERE m2.phone = m.phone
                       ORDER BY m2.id DESC LIMIT 1
                   ) AS last_body,
                   (
                       SELECT direction FROM messages m3
                       WHERE m3.phone = m.phone
                       ORDER BY m3.id DESC LIMIT 1
                   ) AS last_direction,
                   c.id AS customer_id,
                   c.name AS customer_name
            FROM messages m
            LEFT JOIN customers c ON c.phone = m.phone
            GROUP BY m.phone, c.id, c.name
            ORDER BY last_id DESC
            LIMIT %s
            """,
            (limit,),
        ).fetchall()

    return {
        "conversations": [
            {
                "phone": r[0],
                "last_at": r[2].isoformat() if r[2] else None,
                "message_count": r[3],
                "last_body": r[4] or "",
                "last_direction": r[5],
                "customer_id": r[6],
                "customer_name": r[7] or "",
            }
            for r in rows
        ]
    }


@router.get("/conversations/{phone:path}", dependencies=[Depends(require_api_key)])
def get_conversation(phone: str, limit: int = 100) -> dict:
    """Full message history for a WhatsApp phone identifier."""
    limit = max(1, min(limit, 500))
    # Twilio sends whatsapp:+971...; URL path may decode + as space.
    phone = phone.replace(" ", "+")
    if not phone.startswith("whatsapp:") and phone.startswith("+"):
        phone = f"whatsapp:{phone}"

    with get_connection() as conn:
        customer = conn.execute(
            "SELECT id, name, phone FROM customers WHERE phone = %s",
            (phone,),
        ).fetchone()
        rows = conn.execute(
            """
            SELECT id, direction, msg_type, body, created_at
            FROM messages
            WHERE phone = %s
            ORDER BY id DESC
            LIMIT %s
            """,
            (phone, limit),
        ).fetchall()

    messages = [
        {
            "id": r[0],
            "direction": r[1],
            "msg_type": r[2],
            "body": r[3] or "",
            "created_at": r[4].isoformat() if r[4] else None,
        }
        for r in reversed(rows)
    ]
    return {
        "phone": phone,
        "customer": (
            {"id": customer[0], "name": customer[1] or "", "phone": customer[2]}
            if customer
            else None
        ),
        "messages": messages,
    }
