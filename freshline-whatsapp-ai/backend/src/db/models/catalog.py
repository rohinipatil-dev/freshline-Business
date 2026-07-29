"""Catalog model (catalog table)."""

from dataclasses import dataclass


@dataclass
class CatalogItem:
    sku: str
    name: str
    category: str
    brand: str
    moq: float
    price: float
