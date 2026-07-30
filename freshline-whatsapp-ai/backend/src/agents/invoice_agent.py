"""Agent 9 - Invoice + Order ID Agent.

Generates the order ID, calculates totals and VAT, and creates the
invoice JSON via InvoiceService.
"""

from src.services.invoice_service import InvoiceService
from src.workflows.state import FreshlineState


class InvoiceAgent:
    """Finalizes the order into an invoice."""

    def __init__(self, invoice_service: InvoiceService | None = None):
        self.invoice_service = invoice_service or InvoiceService()

    def generate(self, state: FreshlineState, phone: str) -> dict:
        """Generate order ID, totals, VAT, persist order, return invoice JSON."""
        return self.invoice_service.create_order(phone, state)
