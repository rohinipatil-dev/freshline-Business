"""Tests for CatalogService using dedicated TEST- fixture SKUs.

Fixture rows are inserted and removed around each test so results don't
depend on whatever real catalog data is loaded.
"""

import pytest

from src.db.db_connection import get_connection
from src.services.catalog_service import CatalogService

service = CatalogService()

FIXTURES = [
    # (sku, name, category, brand, moq, price)
    ("TEST-TOM-001", "Zz-Test Tomatoes 5kg Box", "Test Vegetables", "TestBrand", 1, 25.00),
    ("TEST-TOM-002", "Zz-Test Tomato Ketchup 500g", "Test Condiments", "TestBrand", 1, 8.00),
    ("TEST-CHK-001", "Zz-Test Chicken Breast 10kg Carton", "Test Poultry", "TestBrand", 1, 120.00),
    ("TEST-EGG-001", "Zz-Test Eggs Tray of 30", "Test Dairy", "TestBrand", 1, 18.00),
    ("TEST-EGP-001", "Zz-Test Eggplant Big GCC 450-550 g", "Test Vegetables", "TestBrand", 1, 4.95),
    ("TEST-CHL-100", "Zz-Test Chilli Long GCC 100 g", "Test Vegetables", "TestBrand", 1, 1.45),
    ("TEST-CHL-200", "Zz-Test Chilli Mix GCC 200 g", "Test Vegetables", "TestBrand", 1, 2.50),
]


@pytest.fixture(autouse=True)
def catalog_fixtures():
    with get_connection() as conn:
        for row in FIXTURES:
            conn.execute(
                "INSERT INTO catalog (sku, name, category, brand, moq, price) "
                "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (sku) DO NOTHING",
                row,
            )
    yield
    with get_connection() as conn:
        conn.execute("DELETE FROM catalog WHERE sku LIKE 'TEST-%'")


def test_get_sku_exact():
    row = service.get_sku("TEST-TOM-001")
    assert row is not None
    assert row["name"] == "Zz-Test Tomatoes 5kg Box"
    assert row["price"] == 25.0


def test_get_sku_missing_returns_none():
    assert service.get_sku("TEST-NOPE-999") is None


def test_exact_name_match_returns_only_the_exact_sku():
    row = service.exact_name_match("Zz-Test Eggs Tray of 30")
    assert row is not None
    assert row["sku"] == "TEST-EGG-001"


def test_search_ranks_plain_product_over_derived():
    # "zz-test tomato" appears in both fixtures; the shorter, more specific
    # product name should rank above the ketchup.
    results = service.search("zz-test tomato")
    skus = [r["sku"] for r in results]
    assert skus.index("TEST-TOM-001") < skus.index("TEST-TOM-002")


def test_search_word_fallback():
    # No full-phrase match; falls back to per-word matching.
    results = service.search("carton zz-test chicken")
    assert any(r["sku"] == "TEST-CHK-001" for r in results)


def test_search_empty_query():
    assert service.search("   ") == []


def test_eggs_do_not_match_eggplant():
    results = service.search("eggs")
    skus = [r["sku"] for r in results]
    assert "TEST-EGG-001" in skus
    assert "TEST-EGP-001" not in skus


def test_eggplant_still_matches_eggplant():
    results = service.search("eggplant")
    assert any(r["sku"] == "TEST-EGP-001" for r in results)


def test_weight_prefers_closest_pack():
    results = service.search("zz-test chilli", weight_grams=200)
    assert results
    assert results[0]["sku"] == "TEST-CHL-200"


def test_search_exact_name_bypasses_ambiguity():
    results = service.search("Zz-Test Chilli Long GCC 100 g")
    assert len(results) == 1
    assert results[0]["sku"] == "TEST-CHL-100"
