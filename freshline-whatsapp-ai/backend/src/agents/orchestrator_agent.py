"""Agent 1 - WhatsApp Orchestrator Agent.

Entry point for all WhatsApp messages. Routes tasks to sub-agents,
maintains conversation state, and renders replies.
"""

import re

from src.agents.address_agent import AddressAgent
from src.agents.catalog_agent import CatalogAgent
from src.agents.dashboard_agent import DashboardAgent
from src.agents.delivery_agent import DeliveryAgent
from src.agents.intent_agent import IntentAgent, IntentResult
from src.agents.order_agent import OrderAgent
from src.agents.quantity_agent import QuantityAgent
from src.agents.transcription_agent import TranscriptionAgent
from src.db.state_store import StateStore
from src.services.catalog_service import is_egg_query, is_eggplant_name
from src.services.invoice_service import InvoiceService
from src.services.openai_service import OpenAIService
from src.utils.choice_parser import looks_like_choice, parse_choice
from src.utils.logger import get_logger
from src.workflows.state import FreshlineState

logger = get_logger(__name__)

HELP_TEXT = (
    "You can send a text or voice note like '2 boxes of tomatoes and 1 tray of eggs', "
    "say 'show me the cart', remove items ('remove the eggs'), "
    "change quantities ('make it 3 boxes'), or reply CONFIRM to place your order."
)

WELCOME_TEXT = (
    "Welcome to Freshline! I'm your WhatsApp ordering assistant.\n\n"
    "Send a text or voice note with what you need — for example:\n"
    "'2 boxes of tomatoes and 1 tray of eggs'\n\n"
    "You can also ask 'is Pepsi available?', say 'show me the cart', "
    "or reply CONFIRM when you're ready to place the order."
)

_GREETING_RE = re.compile(
    r"^\s*(?:hi+|hii+|hello|hey+|heya|hiya|yo|howdy|"
    r"good\s*(?:morning|afternoon|evening|day)|"
    r"hola|salaam|salam|marhaba|as\-?salam(?:u|\s+alaikum)?)"
    r"[\s!?,.]*$",
    re.I,
)


class OrchestratorAgent:
    """Routes incoming WhatsApp messages to the appropriate sub-agent."""

    def __init__(self):
        self.openai = OpenAIService()
        self.transcription_agent = TranscriptionAgent()
        self.intent_agent = IntentAgent(self.openai)
        self.catalog_agent = CatalogAgent()
        self.quantity_agent = QuantityAgent()
        self.order_agent = OrderAgent()
        self.address_agent = AddressAgent()
        self.delivery_agent = DeliveryAgent()
        self.invoice_service = InvoiceService()
        self.dashboard_agent = DashboardAgent()
        self.state_store = StateStore()

    def handle(self, msg: dict) -> str:
        """Handle a parsed WhatsApp message and return the reply text."""
        mtype = msg.get("type")
        phone = msg.get("from") or "unknown"
        heard_prefix = ""

        if mtype == "voice":
            transcript, error = self._transcribe_voice(msg.get("audio"))
            if error:
                return error
            # From here, treat the voice note exactly like typed text.
            body = transcript
            heard_prefix = f'I heard: "{transcript}"\n\n'
            mtype = "text"
        elif mtype in ("button", "list_picker"):
            return f"Got your selection: {msg.get('payload')}"
        else:
            body = (msg.get("body") or "").strip()

        if not body:
            return f"Hello from Freshline! {HELP_TEXT}"

        state = self.state_store.load(phone)

        if state.checkout:
            return heard_prefix + self._handle_checkout(phone, state, body)

        if state.pending_selection:
            reply = self._handle_pending_selection(phone, state, body)
            if reply is not None:
                return heard_prefix + reply
            # Not a selection: pending was cleared, continue normally.

        # Fast-path greetings (skip GPT for "hi" / "hello").
        if _GREETING_RE.match(body):
            return heard_prefix + WELCOME_TEXT

        if not self.openai.is_configured:
            return (
                heard_prefix
                + f'Freshline AI here - you said: "{body}". '
                "(AI understanding is not configured yet.)"
            )

        try:
            result = self.intent_agent.classify(body)
        except Exception:
            logger.exception("Intent classification failed")
            return heard_prefix + "Sorry, I had trouble understanding that. Please try again."

        return heard_prefix + self.route_intent(phone, state, result)

    def _transcribe_voice(self, audio_url: str | None) -> tuple[str | None, str | None]:
        """Return (transcript, error_reply). Exactly one of the two is set."""
        if not audio_url:
            return None, (
                "I couldn't find the audio in that voice note. "
                "Please try again or type your order."
            )
        if not self.transcription_agent.whisper.is_configured:
            return None, (
                "Voice ordering isn't configured yet on this server. "
                "Please type your order for now."
            )
        try:
            transcript = self.transcription_agent.transcribe(audio_url).strip()
        except Exception:
            logger.exception("Voice transcription failed for %s", audio_url)
            return None, (
                "Sorry, I couldn't understand that voice note. "
                "Please try again or type your order."
            )
        if not transcript:
            return None, (
                "I couldn't catch any words in that voice note. "
                "Please try again or type your order."
            )
        return transcript, None

    def route_intent(self, phone: str, state: FreshlineState, result: IntentResult) -> str:
        """Dispatch the classified intent to the responsible agent."""
        prefix_parts: list[str] = []

        # Apply explicit removals first (voice corrections: wrong item → right item).
        if result.remove_products and result.intent != "clear":
            remove_items = [
                {"product": name, "quantity": ""} for name in result.remove_products
            ]
            # Avoid double-removing when intent is already "remove" with same items.
            if result.intent != "remove":
                rem_lines = self._apply_removes(state, remove_items)
                if rem_lines:
                    prefix_parts.extend(rem_lines)

        if result.intent == "add":
            body = self._handle_add(phone, state, result.items)
            return self._join_parts(prefix_parts, body)
        if result.intent == "edit":
            body = self._handle_edit(phone, state, result.items)
            return self._join_parts(prefix_parts, body)
        if result.intent == "remove":
            return self._handle_remove(phone, state, result.items)
        if result.intent == "clear":
            return self._handle_clear(phone, state)
        if result.intent == "confirm":
            return self._handle_confirm(phone, state)
        if result.intent == "show_cart":
            return self._handle_show_cart(state)
        if result.intent == "availability":
            return self._handle_availability(phone, state, result.items)
        if result.intent == "greeting":
            return WELCOME_TEXT
        if result.intent == "order_status":
            return self._handle_status(phone)
        if result.intent == "address":
            saved = self.address_agent.get_saved_address(phone)
            if saved:
                return (
                    f"Your saved delivery address:\n{saved}\n\n"
                    "You can change it during checkout - reply CONFIRM and choose 'new address'."
                )
            return "You have no saved address yet - I'll ask for it when you confirm your order."
        if result.intent == "delivery_slot":
            return "You'll choose a delivery slot during checkout - reply CONFIRM when ready."
        if result.intent == "payment":
            return "You'll choose a payment method during checkout - reply CONFIRM when ready."
        if prefix_parts:
            self.state_store.save(phone, state)
            return self._join_parts(
                prefix_parts,
                "Your order so far:\n" + self.order_agent.summary(state),
            )
        return f"I didn't quite catch that. {HELP_TEXT}"

    @staticmethod
    def _join_parts(prefix_parts: list[str], body: str) -> str:
        if not prefix_parts:
            return body
        return "\n".join(prefix_parts) + "\n\n" + body

    def _handle_add(self, phone: str, state: FreshlineState, items: list) -> str:
        if not items:
            return f"What would you like to order? {HELP_TEXT}"
        return self._process_items(phone, state, items)

    def _process_items(self, phone: str, state: FreshlineState, items: list) -> str:
        """Add items one by one; pause with a numbered question when ambiguous."""
        added, problems = [], []
        for i, entry in enumerate(items):
            parsed = self.quantity_agent.parse(entry.get("quantity", ""))
            match = self.catalog_agent.match(
                entry["product"],
                weight_grams=parsed.weight_grams,
                packaging_hint=parsed.packaging_hint,
            )
            options = match.options
            if not options:
                problems.append(f"- '{entry['product']}' - no catalog match found")
                continue

            qty = parsed.qty

            # When user specifies weight (e.g. "2 kg") or packaging (e.g. "2 box"),
            # auto-select the top-ranked item instead of showing options.
            # Also auto-select for short generic queries (e.g. "tomato 1") — pick cheapest.
            product_words = [w for w in entry["product"].split() if len(w) > 1]
            is_generic_short = len(product_words) <= 1
            auto_select = (
                len(options) == 1
                or parsed.weight_grams is not None
                or parsed.packaging_hint is not None
                or is_generic_short
            )

            if auto_select:
                # For generic queries without weight/packaging, pick cheapest option
                if is_generic_short and parsed.weight_grams is None and parsed.packaging_hint is None:
                    chosen = min(options, key=lambda o: o["price"])
                else:
                    chosen = options[0]
                # If user asked for total weight, compute qty from pack weight
                if parsed.weight_grams is not None and parsed.qty == 1.0:
                    from src.services.catalog_service import name_weight_grams
                    import math
                    pack_wt = name_weight_grams(chosen["name"])
                    if pack_wt and pack_wt > 0:
                        qty = math.ceil(parsed.weight_grams / pack_wt)
                change = self.order_agent.add_item(state, chosen, qty)
                note = " (raised to minimum order quantity)" if change.moq_adjusted else ""
                added.append(f"- {change.item['name']}{note}")
                continue

            # Ambiguous: ask the chef to choose; queue the remaining items.
            state.pending_selection = {
                "qty": qty,
                "options": options,
                "queue": items[i + 1:],
            }
            self.state_store.save(phone, state)

            qty_label = entry.get("quantity") or f"{qty:g}"
            option_lines = [
                f"{n}. {o['name']} - AED {o['price']:.2f}"
                for n, o in enumerate(options, 1)
            ]
            parts = []
            if added:
                parts.append("Added:\n" + "\n".join(added))
            if problems:
                parts.append("Couldn't add:\n" + "\n".join(problems))
            parts.append(
                f"I found several options for '{entry['product']}' ({qty_label}):\n"
                + "\n".join(option_lines)
                + "\n\nReply with the number of the item you want."
            )
            return "\n\n".join(parts)

        self.state_store.save(phone, state)

        parts = []
        if added:
            parts.append("Added:\n" + "\n".join(added))
        if problems:
            parts.append("Couldn't add:\n" + "\n".join(problems))
        parts.append("Your order so far:\n" + self.order_agent.summary(state))
        parts.append("Reply CONFIRM to place the order, or keep adding items.")
        return "\n\n".join(parts)

    def _handle_pending_selection(self, phone: str, state: FreshlineState, body: str):
        """Resolve a numbered product choice; return None if body isn't one."""
        pending = state.pending_selection
        options = pending["options"]

        n = parse_choice(body, len(options))
        if n is not None:
            chosen = options[n - 1]
            state.pending_selection = None
            change = self.order_agent.add_item(state, chosen, pending["qty"])
            note = " (raised to minimum order quantity)" if change.moq_adjusted else ""
            rest = self._process_items(phone, state, pending.get("queue", []))
            return f"Added:\n- {change.item['name']}{note}\n\n{rest}"

        if looks_like_choice(body):
            return (
                f"Please reply with a number between 1 and {len(options)} "
                "(or say 'number one', 'option 2', etc.)."
            )

        # Anything else cancels the question and is handled as a new message.
        state.pending_selection = None
        self.state_store.save(phone, state)
        return None

    def _handle_edit(self, phone: str, state: FreshlineState, items: list) -> str:
        if not items:
            return "Which item should I change, and to what quantity?"

        replies = []
        for entry in items:
            cart_item = self._find_cart_item(state, entry["product"])
            parsed = self.quantity_agent.parse(entry.get("quantity", ""))
            qty = parsed.qty
            if cart_item:
                change = self.order_agent.edit_item(state, cart_item["sku"], qty)
                note = " (raised to minimum order quantity)" if change.moq_adjusted else ""
                replies.append(f"- {change.item['name']}: now {change.item['qty']:g}{note}")
                continue

            match = self.catalog_agent.match(
                entry["product"], weight_grams=parsed.weight_grams,
                packaging_hint=parsed.packaging_hint,
            )
            if not match.found:
                replies.append(f"- '{entry['product']}' - no catalog match found")
                continue
            change = self.order_agent.edit_item(state, match.match["sku"], qty)
            if change.not_in_order:
                replies.append(f"- {match.match['name']} is not in your order yet")
            else:
                note = " (raised to minimum order quantity)" if change.moq_adjusted else ""
                replies.append(f"- {change.item['name']}: now {change.item['qty']:g}{note}")

        self.state_store.save(phone, state)
        return (
            "\n".join(replies)
            + "\n\nYour order so far:\n"
            + self.order_agent.summary(state)
        )

    def _handle_clear(self, phone: str, state: FreshlineState) -> str:
        had_items = bool(state.order_items)
        self.state_store.clear(phone)
        if had_items:
            return "Done - your cart is empty. Send me items to start a new order."
        return f"Your cart was already empty. {HELP_TEXT}"

    def _handle_show_cart(self, state: FreshlineState) -> str:
        if not state.order_items:
            return f"Your cart is empty. {HELP_TEXT}"
        return (
            "Your order so far:\n"
            + self.order_agent.summary(state)
            + "\n\nReply CONFIRM when you're ready, or keep adding items."
        )

    def _handle_availability(self, phone: str, state: FreshlineState, items: list) -> str:
        """List matching catalog products; let the chef pick a number to add 1."""
        if not items:
            return "Which product are you asking about?"

        # Use the first product mention; multi-product availability is rare.
        product = ""
        for entry in items:
            product = (entry.get("product") or "").strip()
            if product:
                break
        if not product:
            return "Which product are you asking about?"

        match = self.catalog_agent.match(product)
        if not match.found:
            return f"I couldn't find '{product}' in the catalog right now."

        options = match.options
        lines = [
            f"{n}. {o['name']} - AED {o['price']:.2f} (MOQ {o['moq']:g})"
            for n, o in enumerate(options, 1)
        ]

        # Enter the same numbered-selection flow as add, default qty = 1,
        # so "6" after an availability list actually adds that SKU.
        state.pending_selection = {
            "qty": 1.0,
            "options": options,
            "queue": [],
        }
        self.state_store.save(phone, state)

        return (
            f"Yes — available options for '{product}':\n"
            + "\n".join(lines)
            + "\n\nReply with the number to add 1 to your order "
            f"(or say e.g. '2 boxes of {product}')."
        )

    def _handle_remove(self, phone: str, state: FreshlineState, items: list) -> str:
        if not items:
            return (
                "Which item should I remove? "
                "Or say 'empty the cart' to remove everything."
            )

        replies = self._apply_removes(state, items)
        self.state_store.save(phone, state)
        if not replies:
            replies = ["- Nothing matched to remove"]
        return (
            "\n".join(replies)
            + "\n\nYour order so far:\n"
            + self.order_agent.summary(state)
        )

    def _apply_removes(self, state: FreshlineState, items: list) -> list[str]:
        """Remove products by cart match first, then catalog SKU."""
        replies: list[str] = []
        for entry in items:
            product = (entry.get("product") or "").strip()
            if not product:
                continue

            cart_item = self._find_cart_item(state, product)
            if cart_item:
                change = self.order_agent.remove_item(state, cart_item["sku"])
                if not change.not_in_order:
                    replies.append(f"- Removed {change.item['name']}")
                    continue

            match = self.catalog_agent.match(product)
            if not match.found:
                replies.append(f"- '{product}' - no catalog match found")
                continue
            change = self.order_agent.remove_item(state, match.match["sku"])
            if change.not_in_order:
                replies.append(f"- {match.match['name']} was not in your order")
            else:
                replies.append(f"- Removed {change.item['name']}")
        return replies

    def _find_cart_item(self, state: FreshlineState, product_text: str) -> dict | None:
        """Best-effort match of a spoken product name to an item already in cart."""
        query = (product_text or "").strip().lower()
        if not query or not state.order_items:
            return None

        q_tokens = set(re.findall(r"[a-z0-9]+", query))
        egg_q = is_egg_query(query)
        best: dict | None = None
        best_score = 0

        for item in state.order_items:
            name = (item.get("name") or "").lower()
            if egg_q and is_eggplant_name(name):
                continue
            if is_eggplant_name(query) and not is_eggplant_name(name):
                continue

            name_tokens = set(re.findall(r"[a-z0-9]+", name))
            score = len(q_tokens & name_tokens)
            if query and query in name:
                score += 5
            for tok in q_tokens:
                if len(tok) > 2 and re.search(rf"\b{re.escape(tok)}\b", name):
                    score += 2
            if score > best_score:
                best = item
                best_score = score

        return best if best_score > 0 else None

    def _handle_confirm(self, phone: str, state: FreshlineState) -> str:
        """Start checkout: address -> delivery slot -> payment -> finalize."""
        if not state.order_items:
            return f"Your order is empty. {HELP_TEXT}"

        saved = self.address_agent.get_saved_address(phone)
        if saved:
            state.checkout = {"stage": "address_choice", "saved_address": saved}
            self.state_store.save(phone, state)
            return (
                f"Deliver to your saved address?\n{saved}\n\n"
                "1. Yes, same address\n2. Use a new address\n\n"
                "Reply with the number (or CANCEL to keep editing your order)."
            )

        state.checkout = {"stage": "address_new"}
        self.state_store.save(phone, state)
        return (
            "Please type your delivery address (building, street, area, emirate). "
            "Or reply CANCEL to keep editing your order."
        )

    # ------------------------------------------------------------------
    # Checkout state machine
    # ------------------------------------------------------------------

    def _handle_checkout(self, phone: str, state: FreshlineState, body: str) -> str:
        if body.strip().upper() == "CANCEL":
            state.checkout = None
            self.state_store.save(phone, state)
            return (
                "Checkout cancelled - your order is unchanged.\n\n"
                "Your order so far:\n" + self.order_agent.summary(state)
                + "\n\nReply CONFIRM when you're ready."
            )

        stage = state.checkout.get("stage")
        if stage == "address_choice":
            return self._checkout_address_choice(phone, state, body)
        if stage == "address_new":
            return self._checkout_address_new(phone, state, body)
        if stage == "slot_choice":
            return self._checkout_slot_choice(phone, state, body)
        if stage == "payment_choice":
            return self._checkout_payment_choice(phone, state, body)

        # Unknown stage - reset defensively.
        logger.error("Unknown checkout stage %r for %s", stage, phone)
        state.checkout = None
        self.state_store.save(phone, state)
        return f"Something went wrong with checkout - let's try again. {HELP_TEXT}"

    def _checkout_address_choice(self, phone: str, state: FreshlineState, body: str) -> str:
        n = parse_choice(body, 2)
        if n == 1:
            state.address = state.checkout["saved_address"]
            return self._checkout_ask_slot(phone, state)
        if n == 2:
            state.checkout = {"stage": "address_new"}
            self.state_store.save(phone, state)
            return "Please type the new delivery address (building, street, area, emirate)."
        return "Please reply 1 (same address), 2 (new address), or CANCEL."

    def _checkout_address_new(self, phone: str, state: FreshlineState, body: str) -> str:
        address = body.strip()
        if not self.address_agent.validate(address):
            return (
                "That doesn't look like a full delivery address yet. Please include "
                "building/shop name, street or area, and emirate "
                "(for example: 'Kitchen 4, Al Quoz Industrial 3, Dubai'), "
                "or reply CANCEL."
            )
        self.address_agent.save_address(phone, address)
        state.address = address
        return self._checkout_ask_slot(phone, state)

    def _checkout_ask_slot(self, phone: str, state: FreshlineState) -> str:
        slots = self.delivery_agent.available_slots()
        state.checkout = {"stage": "slot_choice", "slots": slots}
        self.state_store.save(phone, state)
        lines = [f"{n}. {slot}" for n, slot in enumerate(slots, 1)]
        return "When should we deliver?\n" + "\n".join(lines) + "\n\nReply with the number."

    def _checkout_slot_choice(self, phone: str, state: FreshlineState, body: str) -> str:
        slots = state.checkout.get("slots", [])
        n = parse_choice(body, len(slots))
        if n is None:
            return (
                f"Please reply with a number between 1 and {len(slots)} "
                "(e.g. '1' or 'number one'), or CANCEL."
            )
        state.delivery_slot = slots[n - 1]

        methods = self.delivery_agent.payment_methods()
        state.checkout = {"stage": "payment_choice", "methods": methods}
        self.state_store.save(phone, state)
        lines = [f"{n}. {m}" for n, m in enumerate(methods, 1)]
        return "How would you like to pay?\n" + "\n".join(lines) + "\n\nReply with the number."

    def _checkout_payment_choice(self, phone: str, state: FreshlineState, body: str) -> str:
        methods = state.checkout.get("methods", [])
        n = parse_choice(body, len(methods))
        if n is None:
            return (
                f"Please reply with a number between 1 and {len(methods)} "
                "(e.g. '1' or 'number one'), or CANCEL."
            )
        state.payment_method = methods[n - 1]
        state.checkout = None

        invoice = self.invoice_service.create_order(phone, state)
        # Capture fulfillment fields before clearing conversation state.
        sync_payload = {
            **invoice,
            "phone": phone,
            "status": "confirmed",
            "delivery_slot": state.delivery_slot,
            "payment_method": state.payment_method,
            "delivery_address": state.address,
        }
        self.state_store.clear(phone)
        # Never block the chef confirmation on Function / storage failures.
        self.dashboard_agent.push_order_async(sync_payload)

        lines = [
            f"Order {invoice['order_id']} confirmed! Thank you.",
            "",
            self.order_agent.summary(FreshlineState(order_items=invoice["items"])),
            f"(Subtotal AED {invoice['subtotal']:.2f} + 5% VAT AED {invoice['vat']:.2f})",
            "",
            f"Delivery: {sync_payload['delivery_slot']}",
            f"Address: {sync_payload['delivery_address']}",
            f"Payment: {sync_payload['payment_method']}",
        ]
        return "\n".join(lines)

    def _handle_status(self, phone: str) -> str:
        latest = self.invoice_service.latest_order_status(phone)
        if latest is None:
            return "You have no orders yet. " + HELP_TEXT
        slot = f", delivery {latest['delivery_slot']}" if latest.get("delivery_slot") else ""
        return (
            f"Your latest order {latest['order_id']} is '{latest['status']}' "
            f"(total AED {latest['total']:.2f}{slot})."
        )
