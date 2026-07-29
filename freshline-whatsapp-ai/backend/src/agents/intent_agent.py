"""Agent 3 - Intent Classification Agent.

Extracts intents using an Azure OpenAI GPT model. Supported intents: add,
edit, remove, confirm, address, delivery slot, payment, order status.
"""

from dataclasses import dataclass, field

from src.services.openai_service import OpenAIService

SUPPORTED_INTENTS = [
    "add",
    "edit",
    "remove",
    "clear",
    "confirm",
    "show_cart",
    "availability",
    "greeting",
    "address",
    "delivery_slot",
    "payment",
    "order_status",
    "unknown",
]

SYSTEM_PROMPT = """\
You classify WhatsApp messages from restaurant chefs ordering food supplies.
Messages may be typed OR voice transcripts — understand the customer's meaning
and intent, not just keyword matches. Ignore filler, repetitions, and
speech-to-text glitches when the meaning is clear.

Return a JSON object with exactly these keys:
- "intent": one of add, edit, remove, clear, confirm, show_cart, availability, greeting, address, delivery_slot, payment, order_status, unknown
- "items": a list of objects, each with "product" (the product mentioned) and
  "quantity" (the quantity phrase exactly as said, e.g. "2 boxes", "3 trays",
  "200 grams", "200 gms", "make it 2", "").
- "remove_products": a list of product names to REMOVE from the cart first
  (use [] when nothing should be removed). Use this when the chef rejects a
  wrong item and/or asks to take something off while also ordering something else.

Critical product distinctions:
- "egg" / "eggs" means chicken eggs (trays), NEVER eggplant / aubergine / brinjal.
- "eggplant" / "aubergine" / "brinjal" is the vegetable — keep that word in product.
- Prefer the singular catalog-style product word, but keep "eggs" when they said eggs.

Quantity phrases:
- Keep weight phrases intact ("200 grams", "200 gms", "200g") — do NOT turn them
  into a unit count like "200". Weight describes pack size, not number of boxes.
- "2 boxes", "3 trays", "make it two times", "make it 1" are unit counts.
- If the chef says an exact item name with size/brand details, preserve that exact
  name in "product" instead of shortening it to a generic word like "tomato".

Intent rules:
- "add" = chef wants products (including plain lists like "2 boxes tomatoes, 1 tray eggs").
- "edit" = chef changes the quantity of something already in the order
  (e.g. "make chilli 2", "tomato make it one time", "change lemon to 1").
- "remove" = chef removes a specific product (or products) only
  (e.g. "remove the eggs", "can you remove eggplants from the list",
  "take tomatoes off", "I don't want eggplant"). Put those products in items
  AND in remove_products.
- "clear" = empty/reset the ENTIRE cart ("empty the cart", "clear my order",
  "remove everything", "start fresh", "cancel the order").
- "confirm" = place/finalize the order ("place the order", "okay place the order",
  "confirm", "that's all").
- "show_cart" = show current draft cart.
- "availability" = asks if a product is available WITHOUT ordering a quantity.
- "greeting" = hi/hello/good morning, OR wanting to start ordering / asking what
  you can do (e.g. "I want to order food", "what else can you do?", "help").
- "address" / "delivery_slot" / "payment" / "order_status" as usual.
- Use "unknown" only if none apply. Do not invent products.

Corrections (very important for voice):
- If the chef says the bot got it wrong and states what they actually want
  (e.g. "you wrote eggplant, I don't want eggplant, I want eggs / white eggs"),
  set intent to "add", put the desired product in items (eggs), and put the
  rejected product in remove_products (eggplant).
- "I don't want X" alone → intent "remove" for X.
- Removing one thing and adding another in the same message → intent "add"
  with both remove_products and items filled.
"""


@dataclass
class IntentResult:
    intent: str
    items: list = field(default_factory=list)
    remove_products: list = field(default_factory=list)


class IntentAgent:
    """Classifies chef messages into one of the supported intents."""

    def __init__(self, openai_service: OpenAIService | None = None):
        self.openai = openai_service or OpenAIService()

    def classify(self, text: str) -> IntentResult:
        """Return the intent and extracted items for a chef message."""
        data = self.openai.complete_json(SYSTEM_PROMPT, text)
        intent = data.get("intent", "unknown")
        if intent not in SUPPORTED_INTENTS:
            intent = "unknown"
        items = [
            {"product": i.get("product", ""), "quantity": i.get("quantity", "")}
            for i in data.get("items", [])
            if isinstance(i, dict) and i.get("product")
        ]
        remove_products: list[str] = []
        raw_remove = data.get("remove_products") or []
        if isinstance(raw_remove, list):
            for entry in raw_remove:
                if isinstance(entry, str) and entry.strip():
                    remove_products.append(entry.strip())
                elif isinstance(entry, dict) and entry.get("product"):
                    remove_products.append(str(entry["product"]).strip())
        return IntentResult(
            intent=intent, items=items, remove_products=remove_products
        )
