"""Invoice generation: order IDs, totals, VAT, and order persistence."""

import random
from datetime import datetime, timezone

from src.db.db_connection import get_connection
from src.workflows.state import FreshlineState

VAT_RATE = 0.05  # UAE VAT


class InvoiceService:
    """Builds invoices and persists confirmed orders."""

    def generate_order_id(self) -> str:
        """Generate a human-readable order ID, e.g. FL-20260723-4821."""
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
        return f"FL-{stamp}-{random.randint(1000, 9999)}"

    def build_invoice(self, order_items: list) -> dict:
        """Calculate totals from VAT-inclusive prices, returning invoice JSON.

        Catalog prices are VAT-inclusive shelf prices, so the total is the
        plain sum and the invoice reports the 5% VAT portion within it.
        """
        total = round(sum(i["qty"] * i["price"] for i in order_items), 2)
        subtotal = round(total / (1 + VAT_RATE), 2)
        return {
            "items": order_items,
            "subtotal": subtotal,        # excl. VAT
            "vat": round(total - subtotal, 2),
            "total": total,              # incl. VAT (matches shelf prices)
        }

    def create_order(self, phone: str, state: FreshlineState) -> dict:
        """Persist a confirmed order and return its invoice (with order_id)."""
        invoice = self.build_invoice(state.order_items)
        order_id = self.generate_order_id()

        with get_connection() as conn:
            customer_row = conn.execute(
                """
                INSERT INTO customers (name, phone) VALUES (%s, %s)
                ON CONFLICT (phone) DO UPDATE SET phone = EXCLUDED.phone
                RETURNING id
                """,
                ("", phone),
            ).fetchone()
            customer_id = customer_row[0]

            order_row = conn.execute(
                """
                INSERT INTO orders
                    (customer_id, order_id, status, delivery_slot, payment_method,
                     total, vat, delivery_address)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    customer_id,
                    order_id,
                    "confirmed",
                    state.delivery_slot,
                    state.payment_method,
                    invoice["total"],
                    invoice["vat"],
                    state.address,
                ),
            ).fetchone()
            order_pk = order_row[0]

            for item in state.order_items:
                conn.execute(
                    "INSERT INTO order_items (order_id, sku, name, qty, price) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (order_pk, item["sku"], item["name"], item["qty"], item["price"]),
                )

        invoice["order_id"] = order_id
        return invoice

    def latest_order_status(self, phone: str) -> dict | None:
        """Return {order_id, status, total} for the customer's newest order."""
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT o.order_id, o.status, o.total, o.delivery_slot
                FROM orders o JOIN customers c ON o.customer_id = c.id
                WHERE c.phone = %s
                ORDER BY o.id DESC LIMIT 1
                """,
                (phone,),
            ).fetchone()
        if row is None:
            return None
        return {
            "order_id": row[0],
            "status": row[1],
            "total": float(row[2]),
            "delivery_slot": row[3],
        }
