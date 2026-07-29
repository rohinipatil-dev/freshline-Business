"""Shared conversation state for the Freshline ordering workflow."""

from dataclasses import asdict, dataclass, field
from typing import Optional


@dataclass
class FreshlineState:
    """Conversation-scoped state passed between agents.

    order_items entries: {sku, name, qty, price, moq}
    pending_selection: set while the chef must pick between product options:
        {"qty": float, "options": [catalog rows], "queue": [remaining items]}
    checkout: set during the confirm flow:
        {"stage": "address_choice" | "address_new" | "slot_choice" | "payment_choice",
         "saved_address": str | None, "slots": [str]}
    """

    order_items: list = field(default_factory=list)
    address: Optional[str] = None
    delivery_slot: Optional[str] = None
    payment_method: Optional[str] = None
    pending_confirmation: bool = False
    pending_selection: Optional[dict] = None
    checkout: Optional[dict] = None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "FreshlineState":
        return cls(
            order_items=data.get("order_items", []),
            address=data.get("address"),
            delivery_slot=data.get("delivery_slot"),
            payment_method=data.get("payment_method"),
            pending_confirmation=data.get("pending_confirmation", False),
            pending_selection=data.get("pending_selection"),
            checkout=data.get("checkout"),
        )

    @property
    def subtotal(self) -> float:
        return sum(i["qty"] * i["price"] for i in self.order_items)
