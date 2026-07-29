"""Customer model (customers table)."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Customer:
    id: Optional[int]
    name: str
    phone: str
    default_address: Optional[int] = None
