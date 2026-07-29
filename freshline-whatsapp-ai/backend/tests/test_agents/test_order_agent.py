"""Tests for the OrderAgent state machine (pure, no DB)."""

from src.agents.order_agent import OrderAgent
from src.workflows.state import FreshlineState

TOMATOES = {"sku": "FL-TOM-001", "name": "Tomatoes (5kg box)", "moq": 1, "price": 25.0}
EGGS = {"sku": "FL-EGG-001", "name": "Eggs (tray of 30)", "moq": 2, "price": 18.0}

agent = OrderAgent()


def test_add_item():
    state = FreshlineState()
    change = agent.add_item(state, TOMATOES, 2)
    assert not change.moq_adjusted
    assert state.order_items == [
        {"sku": "FL-TOM-001", "name": "Tomatoes (5kg box)", "qty": 2, "price": 25.0, "moq": 1.0}
    ]


def test_add_below_moq_is_bumped():
    state = FreshlineState()
    change = agent.add_item(state, EGGS, 1)
    assert change.moq_adjusted
    assert state.order_items[0]["qty"] == 2


def test_add_same_sku_merges():
    state = FreshlineState()
    agent.add_item(state, TOMATOES, 2)
    agent.add_item(state, TOMATOES, 3)
    assert len(state.order_items) == 1
    assert state.order_items[0]["qty"] == 5


def test_edit_item():
    state = FreshlineState()
    agent.add_item(state, TOMATOES, 2)
    change = agent.edit_item(state, "FL-TOM-001", 7)
    assert change.item["qty"] == 7


def test_edit_missing_item():
    state = FreshlineState()
    change = agent.edit_item(state, "FL-TOM-001", 7)
    assert change.not_in_order


def test_remove_item():
    state = FreshlineState()
    agent.add_item(state, TOMATOES, 2)
    change = agent.remove_item(state, "FL-TOM-001")
    assert change.removed
    assert state.order_items == []


def test_subtotal_and_summary():
    state = FreshlineState()
    agent.add_item(state, TOMATOES, 2)   # 50.00
    agent.add_item(state, EGGS, 2)       # 36.00
    assert state.subtotal == 86.0
    summary = agent.summary(state)
    assert "2 x Tomatoes (5kg box) - AED 50.00" in summary
    assert "Total (incl. VAT): AED 86.00" in summary
