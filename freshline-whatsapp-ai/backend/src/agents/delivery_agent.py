"""Agent 8 - Delivery Slot Agent.

Offers delivery slots and payment methods. In the sandbox these are
numbered text lists; with a registered WhatsApp sender they become
native list pickers (payload builders exist in src/twilio/).
"""

from datetime import date, timedelta

SLOT_WINDOWS = ["9 AM - 12 PM", "12 PM - 3 PM", "3 PM - 6 PM"]

PAYMENT_METHODS = ["Cash on delivery", "Card on delivery", "Bank transfer"]


class DeliveryAgent:
    """Provides delivery slots and payment method options."""

    def available_slots(self, days_ahead: int = 2) -> list[str]:
        """Next-days delivery windows, e.g. 'Fri 24 Jul, 9 AM - 12 PM'.

        Placeholder logic: real availability will come from the
        delivery-slot-checker Azure Function.
        """
        slots = []
        for offset in range(1, days_ahead + 1):
            day = date.today() + timedelta(days=offset)
            label = day.strftime("%a %d %b")
            slots.extend(f"{label}, {window}" for window in SLOT_WINDOWS)
        return slots

    def payment_methods(self) -> list[str]:
        return list(PAYMENT_METHODS)
