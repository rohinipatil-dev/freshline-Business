"""Order model (orders table)."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Order:
    id: Optional[int]
    customer_id: int
    order_id: str
    status: str
    delivery_slot: Optional[str] = None
    payment_method: Optional[str] = None
    total: float = 0.0
    vat: float = 0.0
