"""Agent 4 - Catalog Matching Agent.

Matches free-form chef product mentions to Freshline catalog SKUs,
with substitution suggestions when there is no confident match.
"""

from dataclasses import dataclass, field

from src.services.catalog_service import CatalogService


@dataclass
class CatalogMatch:
    """Result of matching one product mention against the catalog."""

    query: str
    match: dict | None = None  # best match (catalog row)
    suggestions: list = field(default_factory=list)  # alternates, best-first

    @property
    def found(self) -> bool:
        return self.match is not None

    @property
    def options(self) -> list:
        """All candidate rows, best-first (empty when nothing matched)."""
        return ([self.match] + self.suggestions) if self.found else []


class CatalogAgent:
    """Matches free-form chef requests to catalog SKUs."""

    def __init__(self, catalog_service: CatalogService | None = None):
        self.catalog = catalog_service or CatalogService()

    def match(
        self,
        product_text: str,
        weight_grams: float | None = None,
        packaging_hint: str | None = None,
        limit: int = 8,
    ) -> CatalogMatch:
        """Return the best-matching SKU plus alternate suggestions.

        Never invents SKUs: every result comes from the catalog table.
        Optional weight_grams prefers pack sizes closest to that weight.
        Optional packaging_hint prefers items with that word in their name.
        """
        results = self.catalog.search(
            product_text, limit=limit, weight_grams=weight_grams,
            packaging_hint=packaging_hint,
        )
        if not results:
            return CatalogMatch(query=product_text)
        return CatalogMatch(
            query=product_text,
            match=results[0],
            suggestions=results[1:],
        )
