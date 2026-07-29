"""Agent 5 - Quantity Normalization Agent.

Converts chef language into SKU units. Handles phrases like "2 boxes",
"a tray", "three cartons", and weight-as-pack-size ("200 gms" → 1 pack).
"""

from dataclasses import dataclass
import re

_NUMBER_WORDS = {
    "a": 1,
    "an": 1,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "dozen": 12,
    "half": 0.5,
}

_NUMERAL_RE = re.compile(r"(\d+(?:[.,]\d+)?)")

# Weight / pack-size on the label — not a count of boxes.
_WEIGHT_RE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*(kgs?|kilos?|kilograms?|gms?|grams?|g)\b",
    re.I,
)

# Explicit pack / multiplier language.
_PACK_COUNT_RE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*(x|×|times?|box(?:es)?|trays?|packs?|packets?|"
    r"cartons?|cases?|pcs?|pieces?|units?)\b",
    re.I,
)

_PACKAGING_CANONICAL = {
    "box": "box", "boxes": "box",
    "tray": "tray", "trays": "tray",
    "pack": "pack", "packs": "pack", "packet": "pack", "packets": "pack",
    "carton": "carton", "cartons": "carton",
    "case": "case", "cases": "case",
    "pc": "pcs", "pcs": "pcs", "piece": "pcs", "pieces": "pcs",
    "unit": "pcs", "units": "pcs",
}


@dataclass
class ParsedQuantity:
    """Normalized quantity plus optional pack-weight preference in grams."""

    qty: float
    weight_grams: float | None = None
    packaging_hint: str | None = None  # "box", "tray", "pack", "pcs" etc.


def _to_grams(amount: float, unit: str) -> float:
    unit = unit.lower()
    if unit.startswith("k"):
        return amount * 1000.0
    return amount


class QuantityAgent:
    """Normalizes chef-spoken quantities into a numeric count of SKU units."""

    def parse(self, quantity_text: str) -> ParsedQuantity:
        """Parse a quantity phrase into SKU units and optional weight hint.

        Weight-only phrases like "200 gms" / "200g" mean one pack of that
        size (qty=1), not 200 separate boxes.
        """
        text = (quantity_text or "").strip().lower()
        if not text:
            return ParsedQuantity(qty=1.0)

        weight_grams = None
        wm = _WEIGHT_RE.search(text)
        if wm:
            weight_grams = _to_grams(float(wm.group(1).replace(",", ".")), wm.group(2))

        pack_qty, packaging_hint = self._pack_count_with_hint(text)
        if pack_qty is not None:
            return ParsedQuantity(qty=pack_qty, weight_grams=weight_grams, packaging_hint=packaging_hint)

        # "200 grams of chilli" → 1 unit, prefer ~200 g SKUs.
        if weight_grams is not None:
            return ParsedQuantity(qty=1.0, weight_grams=weight_grams)

        m = _NUMERAL_RE.search(text)
        if m:
            qty = float(m.group(1).replace(",", "."))
            return ParsedQuantity(qty=qty if qty > 0 else 1.0)

        for word in sorted(_NUMBER_WORDS, key=len, reverse=True):
            if re.search(rf"\b{word}\b", text):
                return ParsedQuantity(qty=float(_NUMBER_WORDS[word]))

        return ParsedQuantity(qty=1.0)

    def normalize(self, quantity_text: str) -> float:
        """Parse a quantity phrase into a positive number of SKU units."""
        return self.parse(quantity_text).qty

    def _pack_count(self, text: str) -> float | None:
        """Return qty when chef named packs/boxes/trays/times; else None."""
        result, _ = self._pack_count_with_hint(text)
        return result

    def _pack_count_with_hint(self, text: str) -> tuple[float | None, str | None]:
        """Return (qty, packaging_hint) when chef named packs/boxes/trays; else (None, None)."""
        m = _PACK_COUNT_RE.search(text)
        if m:
            qty = float(m.group(1).replace(",", "."))
            unit_word = m.group(2).lower().rstrip("s").rstrip("e")  # "boxes" → "box"
            hint = _PACKAGING_CANONICAL.get(m.group(2).lower())
            return (qty if qty > 0 else 1.0, hint)

        for word, value in sorted(_NUMBER_WORDS.items(), key=lambda kv: -len(kv[0])):
            pat = re.search(
                rf"\b{re.escape(word)}\s*(x|×|times?|box(?:es)?|trays?|packs?|"
                rf"packets?|cartons?|cases?|pcs?|pieces?|units?)\b",
                text,
                re.I,
            )
            if pat:
                hint = _PACKAGING_CANONICAL.get(pat.group(1).lower())
                return (float(value), hint)
        return (None, None)
