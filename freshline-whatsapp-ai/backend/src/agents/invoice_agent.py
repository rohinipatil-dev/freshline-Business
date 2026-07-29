"""Agent 9 - Invoice + Order ID Agent.

Generates the order ID, calculates totals and VAT, and creates the
invoice JSON.
"""

from src.services.invoice_service import InvoiceService


class InvoiceAgent:
    """Finalizes the order into an invoice."""

    def __init__(self):
        self.invoice_service = InvoiceService()

    def generate(self, state) -> dict:
        """Generate order ID, totals, VAT, and invoice JSON for a confirmed order."""
        raise NotImplementedError
