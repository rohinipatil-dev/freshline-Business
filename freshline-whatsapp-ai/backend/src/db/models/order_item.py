"""Order item model (order_items table)."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class OrderItem:
    id: Optional[int]
    order_id: int
    sku: str
    name: str
    qty: float
    price: float
