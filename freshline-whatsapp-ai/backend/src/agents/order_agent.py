"""Agent 6 - Order Builder Agent.

Maintains the order state machine. Adds, edits, and removes items while
ensuring MOQ compliance.
"""

from dataclasses import dataclass

from src.workflows.state import FreshlineState


@dataclass
class OrderChange:
    """Outcome of one order mutation, for building the reply text."""

    item: dict | None
    moq_adjusted: bool = False
    removed: bool = False
    not_in_order: bool = False


class OrderAgent:
    """Builds and mutates the in-progress order held in FreshlineState."""

    def add_item(self, state: FreshlineState, catalog_row: dict, qty: float) -> OrderChange:
        """Add (or merge) an item, bumping quantity up to the SKU's MOQ."""
        moq = float(catalog_row["moq"])
        adjusted = qty < moq
        qty = max(qty, moq)

        for item in state.order_items:
            if item["sku"] == catalog_row["sku"]:
                item["qty"] += qty
                return OrderChange(item=item, moq_adjusted=adjusted)

        item = {
            "sku": catalog_row["sku"],
            "name": catalog_row["name"],
            "qty": qty,
            "price": float(catalog_row["price"]),
            "moq": moq,
        }
        state.order_items.append(item)
        return OrderChange(item=item, moq_adjusted=adjusted)

    def edit_item(self, state: FreshlineState, sku: str, qty: float) -> OrderChange:
        """Set the quantity of an existing order item (respecting MOQ)."""
        for item in state.order_items:
            if item["sku"] == sku:
                adjusted = qty < item["moq"]
                item["qty"] = max(qty, item["moq"])
                return OrderChange(item=item, moq_adjusted=adjusted)
        return OrderChange(item=None, not_in_order=True)

    def remove_item(self, state: FreshlineState, sku: str) -> OrderChange:
        """Remove an item from the order."""
        for item in list(state.order_items):
            if item["sku"] == sku:
                state.order_items.remove(item)
                return OrderChange(item=item, removed=True)
        return OrderChange(item=None, not_in_order=True)

    @staticmethod
    def summary(state: FreshlineState) -> str:
        """Human-readable order summary for WhatsApp."""
        if not state.order_items:
            return "Your order is empty."
        lines = [
            f"- {i['qty']:g} x {i['name']} - AED {i['qty'] * i['price']:.2f}"
            for i in state.order_items
        ]
        lines.append(f"Total (incl. VAT): AED {state.subtotal:.2f}")
        return "\n".join(lines)
