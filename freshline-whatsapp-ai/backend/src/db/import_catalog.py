"""Import / update the Freshline catalog from an Excel export.

Usage:
    python -m src.db.import_catalog data/Freshline_catlog.xlsx [--prune]

Upserts every row by SKU (insert new, update existing), so it can be
re-run whenever prices, MOQs, or stock change. With --prune, SKUs that
are no longer in the sheet are removed (sold-out / delisted products).

Column mapping (Excel -> catalog table):
    Sku Code FreshLine   -> sku
    Product Description  -> name
    Category             -> category
    Brand                -> brand
    Customer MOQ         -> moq (default 1)
    RSP With VAT         -> price (VAT-inclusive shelf price, stored as-is;
                            invoices report the 5% VAT portion within it).
"""

import argparse
import math

import pandas as pd

from src.db.db_connection import close_pool, get_connection
from src.utils.logger import get_logger

logger = get_logger(__name__)

VAT_RATE = 0.05


def _clean(value, default=""):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return default
    return str(value).strip()


def load_rows(xlsx_path: str) -> list[dict]:
    """Read the Excel export and map it to catalog rows."""
    df = pd.read_excel(xlsx_path)
    df.columns = [c.strip() for c in df.columns]  # 'Product Description\n' -> ...

    rows, skipped = [], 0
    for rec in df.to_dict("records"):
        sku = _clean(rec.get("Sku Code FreshLine"))
        name = _clean(rec.get("Product Description"))
        rsp = rec.get("RSP With VAT")
        if not sku or not name or rsp is None or math.isnan(float(rsp)):
            skipped += 1
            continue

        moq_raw = rec.get("Customer MOQ")
        moq = float(moq_raw) if moq_raw is not None and not math.isnan(float(moq_raw)) else 1.0

        rows.append(
            {
                "sku": sku,
                "name": name,
                "category": _clean(rec.get("Category")),
                "brand": _clean(rec.get("Brand")),
                "moq": max(moq, 1.0),
                "price": round(float(rsp), 2),
            }
        )

    if skipped:
        logger.warning("Skipped %d rows with missing SKU/name/price", skipped)
    return rows


def import_catalog(xlsx_path: str, prune: bool = False) -> dict:
    """Upsert catalog rows; optionally prune SKUs absent from the sheet."""
    rows = load_rows(xlsx_path)
    if not rows:
        raise ValueError(
            "No importable rows found. Expected columns: "
            "'Sku Code FreshLine', 'Product Description', 'RSP With VAT'."
        )

    with get_connection() as conn:
        for r in rows:
            conn.execute(
                """
                INSERT INTO catalog (sku, name, category, brand, moq, price)
                VALUES (%(sku)s, %(name)s, %(category)s, %(brand)s, %(moq)s, %(price)s)
                ON CONFLICT (sku) DO UPDATE SET
                    name = EXCLUDED.name,
                    category = EXCLUDED.category,
                    brand = EXCLUDED.brand,
                    moq = EXCLUDED.moq,
                    price = EXCLUDED.price
                """,
                r,
            )

        pruned = 0
        if prune:
            skus = [r["sku"] for r in rows]
            result = conn.execute(
                "DELETE FROM catalog WHERE NOT (sku = ANY(%s))", (skus,)
            )
            pruned = result.rowcount

        total = conn.execute("SELECT count(*) FROM catalog").fetchone()[0]

    return {"imported": len(rows), "pruned": pruned, "total_in_db": total}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xlsx", help="Path to the catalog Excel file")
    parser.add_argument(
        "--prune",
        action="store_true",
        help="Delete SKUs not present in the sheet (delisted/out of stock)",
    )
    args = parser.parse_args()
    try:
        stats = import_catalog(args.xlsx, prune=args.prune)
        print(
            f"Imported/updated {stats['imported']} SKUs"
            + (f", pruned {stats['pruned']}" if args.prune else "")
            + f". Catalog now has {stats['total_in_db']} products."
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    finally:
        close_pool()
