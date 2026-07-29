"""End-to-end cart flow: add -> remove -> confirm, against the local dev DB.

The intent agent is mocked (no OpenAI call); catalog, state store, and
order persistence use the real local Postgres.
"""

import pytest

from src.agents.intent_agent import IntentResult
from src.agents.orchestrator_agent import OrchestratorAgent
from src.db.db_connection import get_connection

PHONE = "whatsapp:+971500000999"  # dedicated test number

FIXTURES = [
    ("TEST-TOM-001", "Zz-Test Tomatoes 5kg Box", "Test Vegetables", "TestBrand", 1, 25.00),
    ("TEST-EGG-001", "Zz-Test Eggs Tray of 30", "Test Dairy", "TestBrand", 2, 18.00),
    ("TEST-RB-001", "Zz-Test Energy Drink 250 ml", "Test Beverages", "TestBrand", 1, 9.45),
    ("TEST-RB-002", "Zz-Test Energy Drink 355 ml", "Test Beverages", "TestBrand", 1, 19.95),
]


@pytest.fixture()
def orchestrator(monkeypatch):
    orch = OrchestratorAgent()
    monkeypatch.setattr(orch.openai.__class__, "is_configured", property(lambda self: True))
    # Clean slate for the test phone number, plus dedicated catalog rows.
    with get_connection() as conn:
        for row in FIXTURES:
            conn.execute(
                "INSERT INTO catalog (sku, name, category, brand, moq, price) "
                "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (sku) DO NOTHING",
                row,
            )
        conn.execute("DELETE FROM conversation_state WHERE phone = %s", (PHONE,))
        conn.execute(
            "DELETE FROM order_items WHERE order_id IN "
            "(SELECT o.id FROM orders o JOIN customers c ON o.customer_id = c.id "
            "WHERE c.phone = %s)",
            (PHONE,),
        )
        conn.execute(
            "DELETE FROM orders WHERE customer_id IN "
            "(SELECT id FROM customers WHERE phone = %s)",
            (PHONE,),
        )
        conn.execute(
            "UPDATE customers SET default_address = NULL WHERE phone = %s", (PHONE,)
        )
        conn.execute(
            "DELETE FROM addresses WHERE customer_id IN "
            "(SELECT id FROM customers WHERE phone = %s)",
            (PHONE,),
        )
    yield orch
    with get_connection() as conn:
        conn.execute("DELETE FROM catalog WHERE sku LIKE 'TEST-%'")


def _classify_as(orch, monkeypatch, result: IntentResult):
    monkeypatch.setattr(orch.intent_agent, "classify", lambda text: result)


def test_full_cart_flow(orchestrator, monkeypatch):
    # 1. Add two products.
    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="add",
            items=[
                {"product": "zz-test tomatoes", "quantity": "2 boxes"},
                {"product": "zz-test eggs", "quantity": "1 tray"},
            ],
        ),
    )
    reply = orchestrator.handle({"type": "text", "body": "order", "from": PHONE})
    assert "Zz-Test Tomatoes 5kg Box" in reply
    assert "raised to minimum order quantity" in reply  # eggs MOQ is 2
    assert "Reply CONFIRM" in reply

    # 2. Remove the eggs.
    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(intent="remove", items=[{"product": "zz-test eggs", "quantity": ""}]),
    )
    reply = orchestrator.handle({"type": "text", "body": "remove eggs", "from": PHONE})
    assert "Removed Zz-Test Eggs Tray of 30" in reply

    # 3. Confirm starts checkout: no saved address yet -> asked to type one.
    _classify_as(orchestrator, monkeypatch, IntentResult(intent="confirm"))
    reply = orchestrator.handle({"type": "text", "body": "confirm", "from": PHONE})
    assert "type your delivery address" in reply

    # 3a. Too-short address is rejected.
    reply = orchestrator.handle({"type": "text", "body": "Dubai", "from": PHONE})
    assert "too short" in reply

    # 3b. Valid address -> delivery slot options.
    reply = orchestrator.handle(
        {"type": "text", "body": "Kitchen 4, Al Quoz Industrial 3, Dubai", "from": PHONE}
    )
    assert "When should we deliver?" in reply
    assert "1." in reply

    # 3c. Pick slot 1 -> payment options.
    reply = orchestrator.handle({"type": "text", "body": "1", "from": PHONE})
    assert "How would you like to pay?" in reply
    assert "1. Cash on delivery" in reply

    # 3d. Pick payment 1 -> order finalized. Prices are VAT-inclusive:
    #     2 x 25.00 = 50.00 total, of which 5% VAT is 2.38 (subtotal 47.62).
    reply = orchestrator.handle({"type": "text", "body": "1", "from": PHONE})
    assert "confirmed! Thank you." in reply
    assert "Total (incl. VAT): AED 50.00" in reply
    assert "(Subtotal AED 47.62 + 5% VAT AED 2.38)" in reply
    assert "Address: Kitchen 4, Al Quoz Industrial 3, Dubai" in reply
    assert "Payment: Cash on delivery" in reply

    # 4. Order is persisted and cart is cleared.
    _classify_as(orchestrator, monkeypatch, IntentResult(intent="order_status"))
    reply = orchestrator.handle({"type": "text", "body": "status", "from": PHONE})
    assert "'confirmed'" in reply
    assert "delivery" in reply

    _classify_as(orchestrator, monkeypatch, IntentResult(intent="confirm"))
    reply = orchestrator.handle({"type": "text", "body": "confirm", "from": PHONE})
    assert "Your order is empty" in reply


def test_checkout_saved_address_and_cancel(orchestrator, monkeypatch):
    orchestrator.address_agent.save_address(PHONE, "Kitchen 9, JLT Cluster D, Dubai")

    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="add",
            items=[{"product": "zz-test tomatoes", "quantity": "1 box"}],
        ),
    )
    orchestrator.handle({"type": "text", "body": "1 box tomatoes", "from": PHONE})

    # Confirm offers the saved address.
    _classify_as(orchestrator, monkeypatch, IntentResult(intent="confirm"))
    reply = orchestrator.handle({"type": "text", "body": "confirm", "from": PHONE})
    assert "Deliver to your saved address?" in reply
    assert "Kitchen 9, JLT Cluster D, Dubai" in reply

    # CANCEL exits checkout with the cart intact.
    reply = orchestrator.handle({"type": "text", "body": "cancel", "from": PHONE})
    assert "Checkout cancelled" in reply
    assert "Zz-Test Tomatoes 5kg Box" in reply

    # Confirm again, choose the saved address, finish the flow.
    reply = orchestrator.handle({"type": "text", "body": "confirm", "from": PHONE})
    assert "Deliver to your saved address?" in reply
    reply = orchestrator.handle({"type": "text", "body": "1", "from": PHONE})
    assert "When should we deliver?" in reply
    reply = orchestrator.handle({"type": "text", "body": "2", "from": PHONE})
    assert "How would you like to pay?" in reply
    reply = orchestrator.handle({"type": "text", "body": "3", "from": PHONE})
    assert "confirmed! Thank you." in reply
    assert "Address: Kitchen 9, JLT Cluster D, Dubai" in reply
    assert "Payment: Bank transfer" in reply


def test_checkout_rejects_order_text_as_address(orchestrator, monkeypatch):
    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="add",
            items=[{"product": "zz-test tomatoes", "quantity": "1 box"}],
        ),
    )
    orchestrator.handle({"type": "text", "body": "1 box tomatoes", "from": PHONE})

    _classify_as(orchestrator, monkeypatch, IntentResult(intent="confirm"))
    reply = orchestrator.handle({"type": "text", "body": "confirm", "from": PHONE})
    assert "type your delivery address" in reply

    reply = orchestrator.handle(
        {"type": "text", "body": "Tomato Bunch GCC 900-1100 g 10 boxes", "from": PHONE}
    )
    assert "doesn't look like a full delivery address" in reply


def test_clear_cart(orchestrator, monkeypatch):
    # Add an item, then clear the whole cart.
    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="add",
            items=[{"product": "zz-test tomatoes", "quantity": "2 boxes"}],
        ),
    )
    orchestrator.handle({"type": "text", "body": "2 boxes tomatoes", "from": PHONE})

    _classify_as(orchestrator, monkeypatch, IntentResult(intent="clear"))
    reply = orchestrator.handle({"type": "text", "body": "empty the cart", "from": PHONE})
    assert "your cart is empty" in reply

    # Clearing again reports it was already empty.
    reply = orchestrator.handle({"type": "text", "body": "empty the cart", "from": PHONE})
    assert "already empty" in reply


def test_show_cart(orchestrator, monkeypatch):
    _classify_as(orchestrator, monkeypatch, IntentResult(intent="show_cart"))
    reply = orchestrator.handle({"type": "text", "body": "show me the cart", "from": PHONE})
    assert "Your cart is empty" in reply

    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="add",
            items=[{"product": "zz-test tomatoes", "quantity": "2 boxes"}],
        ),
    )
    orchestrator.handle({"type": "text", "body": "2 boxes tomatoes", "from": PHONE})

    _classify_as(orchestrator, monkeypatch, IntentResult(intent="show_cart"))
    reply = orchestrator.handle({"type": "text", "body": "show me the cart", "from": PHONE})
    assert "Your order so far:" in reply
    assert "2 x Zz-Test Tomatoes 5kg Box" in reply
    assert "Total (incl. VAT): AED 50.00" in reply
    assert "Reply CONFIRM" in reply


def test_voice_note_transcribed_then_added(orchestrator, monkeypatch):
    monkeypatch.setattr(
        orchestrator.transcription_agent,
        "transcribe",
        lambda audio_url: "2 boxes of zz-test tomatoes",
    )
    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="add",
            items=[{"product": "zz-test tomatoes", "quantity": "2 boxes"}],
        ),
    )
    reply = orchestrator.handle(
        {
            "type": "voice",
            "audio": "https://api.twilio.com/media/ME-voice-test",
            "from": PHONE,
        }
    )
    assert 'I heard: "2 boxes of zz-test tomatoes"' in reply
    assert "Added:" in reply
    assert "Zz-Test Tomatoes 5kg Box" in reply


def test_voice_transcription_failure(orchestrator, monkeypatch):
    def boom(_url):
        raise RuntimeError("whisper down")

    monkeypatch.setattr(orchestrator.transcription_agent, "transcribe", boom)
    monkeypatch.setattr(
        orchestrator.transcription_agent.whisper.__class__,
        "is_configured",
        property(lambda self: True),
    )
    reply = orchestrator.handle(
        {"type": "voice", "audio": "https://api.twilio.com/media/ME-fail", "from": PHONE}
    )
    assert "couldn't understand that voice note" in reply


def test_ambiguous_product_asks_for_choice(orchestrator, monkeypatch):
    # "zz-test energy drink" matches two fixtures -> numbered options.
    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="add",
            items=[{"product": "zz-test energy drink", "quantity": "2 boxes"}],
        ),
    )
    reply = orchestrator.handle({"type": "text", "body": "2 boxes energy drink", "from": PHONE})
    assert "I found several options" in reply
    assert "1. Zz-Test Energy Drink 250 ml - AED 9.45" in reply
    assert "2. Zz-Test Energy Drink 355 ml - AED 19.95" in reply
    assert "Reply with the number" in reply

    # Out-of-range selection is re-asked.
    reply = orchestrator.handle({"type": "text", "body": "7", "from": PHONE})
    assert "between 1 and 2" in reply

    # Voice-style "number one" selects option 1.
    reply = orchestrator.handle({"type": "text", "body": "number one", "from": PHONE})
    assert "Added:\n- Zz-Test Energy Drink 250 ml" in reply
    assert "2 x Zz-Test Energy Drink 250 ml - AED 18.90" in reply


def test_exact_catalog_name_adds_without_choice(orchestrator, monkeypatch):
    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="add",
            items=[{"product": "Zz-Test Energy Drink 355 ml", "quantity": "2 boxes"}],
        ),
    )
    reply = orchestrator.handle(
        {"type": "text", "body": "Zz-Test Energy Drink 355 ml 2 boxes", "from": PHONE}
    )
    assert "I found several options" not in reply
    assert "2 x Zz-Test Energy Drink 355 ml - AED 39.90" in reply


def test_availability_lists_without_adding(orchestrator, monkeypatch):
    _classify_as(
        orchestrator,
        monkeypatch,
        IntentResult(
            intent="availability",
            items=[{"product": "zz-test energy drink", "quantity": ""}],
        ),
    )
    reply = orchestrator.handle(
        {"type": "text", "body": "is zz-test energy drink available?", "from": PHONE}
    )
    assert "Yes — available options" in reply
    assert "Zz-Test Energy Drink 250 ml" in reply
    assert "Reply with the number to add 1" in reply

    # Picking a number after availability adds that SKU (qty 1).
    reply = orchestrator.handle({"type": "text", "body": "2", "from": PHONE})
    assert "Added:\n- Zz-Test Energy Drink 355 ml" in reply
    assert "1 x Zz-Test Energy Drink 355 ml" in reply


def test_greeting_welcome(orchestrator, monkeypatch):
    reply = orchestrator.handle({"type": "text", "body": "Hi", "from": PHONE})
    assert "Welcome to Freshline" in reply
    assert "voice note" in reply.lower() or "text or voice" in reply.lower()

    reply = orchestrator.handle({"type": "text", "body": "good morning", "from": PHONE})
    assert "Welcome to Freshline" in reply
