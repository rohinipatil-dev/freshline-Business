"""Address model (addresses table)."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Address:
    id: Optional[int]
    customer_id: int
    address_text: str
    is_default: bool = False
