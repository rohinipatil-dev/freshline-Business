"""Quick manual check of catalog search after an import."""

from src.db.db_connection import close_pool
from src.services.catalog_service import CatalogService

s = CatalogService()

print("search: 'red bull sugar free'")
for r in s.search("red bull sugar free"):
    print(f"  {r['sku']}: {r['name']} | {r['brand']} | AED {r['price']} | MOQ {r['moq']:g}")

print("search: 'coke zero'")
for r in s.search("coke zero"):
    print(f"  {r['sku']}: {r['name']}")

close_pool()
