"""Catalog lookup service: SKU queries and fuzzy name matching.

Matching starts with Postgres ILIKE over name/category/brand, then
re-ranks in Python so whole-word product names beat substring traps
(eggs ≠ eggplant) and optional pack weights prefer the closest size.
"""

from __future__ import annotations

import re

from src.db.db_connection import get_connection

_COLUMNS = "sku, name, category, brand, moq, price"

_TOKEN_RE = re.compile(r"[a-z0-9]+", re.I)

_WEIGHT_IN_NAME_RE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*(?:to|-|–|—)\s*(\d+(?:[.,]\d+)?)\s*(kgs?|gms?|grams?|g)\b|"
    r"(\d+(?:[.,]\d+)?)\s*(kgs?|gms?|grams?|g)\b",
    re.I,
)

# Queries that mean chicken eggs, not eggplant / aubergine.
_EGG_QUERY_TOKENS = frozenset({"egg", "eggs"})
_EGGPLANT_NAME_RE = re.compile(r"\b(?:eggplant|aubergine|brinjal)\b", re.I)
_EGG_NAME_RE = re.compile(r"\beggs?\b", re.I)


def _row_to_dict(row) -> dict:
    return {
        "sku": row[0],
        "name": row[1],
        "category": row[2],
        "brand": row[3],
        "moq": float(row[4]),
        "price": float(row[5]),
    }


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text or "")]


def _to_grams(amount: float, unit: str) -> float:
    return amount * 1000.0 if unit.lower().startswith("k") else amount


def _normalize_name(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def name_weight_grams(name: str) -> float | None:
    """Best-effort pack weight in grams parsed from a catalog name."""
    m = _WEIGHT_IN_NAME_RE.search(name or "")
    if not m:
        return None
    if m.group(1) and m.group(2):
        lo = _to_grams(float(m.group(1).replace(",", ".")), m.group(3))
        hi = _to_grams(float(m.group(2).replace(",", ".")), m.group(3))
        return (lo + hi) / 2.0
    return _to_grams(float(m.group(4).replace(",", ".")), m.group(5))


def is_egg_query(query: str) -> bool:
    toks = set(_tokens(query))
    if toks & {"eggplant", "aubergine", "brinjal"}:
        return False
    return bool(toks & _EGG_QUERY_TOKENS)


def is_eggplant_name(name: str) -> bool:
    return bool(_EGGPLANT_NAME_RE.search(name or ""))


class CatalogService:
    """Provides SKU lookup and fuzzy search over the Freshline catalog."""

    def get_sku(self, sku: str) -> dict | None:
        """Fetch a single catalog row by exact SKU."""
        with get_connection() as conn:
            row = conn.execute(
                f"SELECT {_COLUMNS} FROM catalog WHERE sku = %s", (sku,)
            ).fetchone()
        return _row_to_dict(row) if row else None

    def exact_name_match(self, query: str) -> dict | None:
        """Return a row only when the spoken name matches a catalog name exactly."""
        query = (query or "").strip()
        if not query:
            return None

        normalized = _normalize_name(query)
        with get_connection() as conn:
            rows = conn.execute(
                f"SELECT {_COLUMNS} FROM catalog WHERE lower(name) = lower(%s)",
                (query,),
            ).fetchall()
            if not rows:
                rows = conn.execute(
                    f"SELECT {_COLUMNS} FROM catalog WHERE name ILIKE %s LIMIT 50",
                    (f"%{query}%",),
                ).fetchall()

        for row in rows:
            item = _row_to_dict(row)
            if _normalize_name(item["name"]) == normalized:
                return item
        return None

    def search(
        self,
        query: str,
        limit: int = 5,
        weight_grams: float | None = None,
        packaging_hint: str | None = None,
    ) -> list[dict]:
        """Search the catalog for products matching the query text.

        Tries the full phrase first, then falls back to matching any word
        (ignoring short stop-words like "of"). Results are re-ranked so:
        - "eggs" does not prefer "eggplant"
        - an optional target pack weight prefers the closest size
        """
        query = (query or "").strip()
        if not query:
            return []

        exact = self.exact_name_match(query)
        if exact is not None:
            return [exact]

        # Pull a wider candidate pool, then re-rank / filter in Python.
        fetch_limit = max(limit * 6, 24)
        pattern = f"%{query}%"
        with get_connection() as conn:
            rows = conn.execute(
                f"""
                SELECT {_COLUMNS} FROM catalog
                WHERE name ILIKE %s OR category ILIKE %s OR brand ILIKE %s
                ORDER BY
                    (name ILIKE %s) DESC,
                    CASE WHEN POSITION(lower(%s) IN lower(name)) > 0
                         THEN POSITION(lower(%s) IN lower(name)) ELSE 9999 END,
                    LENGTH(name)
                LIMIT %s
                """,
                (pattern, pattern, pattern, pattern, query, query, fetch_limit),
            ).fetchall()

            if not rows:
                words = [w for w in query.split() if len(w) > 2]
                if words:
                    clauses = " OR ".join(["name ILIKE %s"] * len(words))
                    score = " + ".join(
                        ["(CASE WHEN name ILIKE %s THEN 1 ELSE 0 END)"] * len(words)
                    )
                    patterns = [f"%{w}%" for w in words]
                    rows = conn.execute(
                        f"SELECT {_COLUMNS} FROM catalog WHERE {clauses} "
                        f"ORDER BY ({score}) DESC, LENGTH(name) LIMIT %s",
                        patterns + patterns + [fetch_limit],
                    ).fetchall()

        candidates = [_row_to_dict(r) for r in rows]
        return self._rank(query, candidates, limit=limit, weight_grams=weight_grams, packaging_hint=packaging_hint)

    def _rank(
        self,
        query: str,
        candidates: list[dict],
        limit: int,
        weight_grams: float | None,
        packaging_hint: str | None = None,
    ) -> list[dict]:
        q_tokens = _tokens(query)
        egg_q = is_egg_query(query)

        # Packaging keyword mappings for name matching
        _PKG_NAME_KEYWORDS: dict[str, list[str]] = {
            "box": ["box"],
            "tray": ["tray"],
            "pack": ["pack"],
            "carton": ["carton"],
            "case": ["case"],
        }

        scored: list[tuple[tuple, dict]] = []
        for row in candidates:
            name = row["name"] or ""
            if egg_q and is_eggplant_name(name):
                continue
            if egg_q and not _EGG_NAME_RE.search(name):
                egg_penalty = 50
            else:
                egg_penalty = 0

            name_l = name.lower()
            name_tokens = set(_tokens(name))
            q_set = set(q_tokens)

            overlap = len(q_set & name_tokens)
            whole_word_hits = sum(
                1
                for t in q_tokens
                if len(t) > 2 and re.search(rf"\b{re.escape(t)}\b", name_l)
            )
            phrase_bonus = 8 if query.lower() in name_l else 0
            prefix_bonus = 3 if name_l.startswith(query.lower()) else 0

            # Packaging hint: strongly prefer items whose name contains the keyword
            pkg_bonus = 0.0
            if packaging_hint and packaging_hint in _PKG_NAME_KEYWORDS:
                for kw in _PKG_NAME_KEYWORDS[packaging_hint]:
                    if kw in name_l:
                        pkg_bonus = 60.0
                        break

            weight_penalty = 0.0
            if weight_grams is not None:
                nw = name_weight_grams(name)
                if nw is None:
                    weight_penalty = 400.0
                else:
                    weight_penalty = abs(nw - weight_grams)

            # Higher score is better; weight penalty divided by 10 (stronger than before).
            score = (
                phrase_bonus * 10
                + whole_word_hits * 20
                + overlap * 8
                + prefix_bonus
                + pkg_bonus
                - egg_penalty
                - weight_penalty / 10.0
                - len(name) / 100.0
            )
            scored.append(((-score, weight_penalty, len(name)), row))

        scored.sort(key=lambda x: x[0])
        ranked = [row for _, row in scored]

        if egg_q and not ranked:
            ranked = [
                r for r in candidates if not is_eggplant_name(r.get("name") or "")
            ]

        return ranked[:limit]
