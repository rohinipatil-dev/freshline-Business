"""Tests for IntentAgent with a mocked OpenAI service."""

from unittest.mock import MagicMock

from src.agents.intent_agent import IntentAgent


def _agent_returning(payload: dict) -> IntentAgent:
    mock_openai = MagicMock()
    mock_openai.complete_json.return_value = payload
    return IntentAgent(mock_openai)


def test_add_intent_with_items():
    agent = _agent_returning(
        {
            "intent": "add",
            "items": [
                {"product": "tomato", "quantity": "2 boxes"},
                {"product": "egg", "quantity": "1 tray"},
            ],
        }
    )
    result = agent.classify("2 boxes tomatoes and a tray of eggs")
    assert result.intent == "add"
    assert len(result.items) == 2
    assert result.items[0]["product"] == "tomato"


def test_unsupported_intent_maps_to_unknown():
    agent = _agent_returning({"intent": "weather_report", "items": []})
    assert agent.classify("nice day").intent == "unknown"


def test_items_without_product_are_dropped():
    agent = _agent_returning(
        {"intent": "add", "items": [{"quantity": "2"}, {"product": "chicken", "quantity": ""}]}
    )
    result = agent.classify("2 chicken")
    assert result.items == [{"product": "chicken", "quantity": ""}]


def test_missing_keys_default_safely():
    agent = _agent_returning({})
    result = agent.classify("hello")
    assert result.intent == "unknown"
    assert result.items == []
    assert result.remove_products == []


def test_remove_products_parsed():
    agent = _agent_returning(
        {
            "intent": "add",
            "items": [{"product": "eggs", "quantity": "3 trays"}],
            "remove_products": ["eggplant", {"product": "aubergine"}],
        }
    )
    result = agent.classify("I don't want eggplant I want eggs")
    assert result.intent == "add"
    assert result.items[0]["product"] == "eggs"
    assert result.remove_products == ["eggplant", "aubergine"]
