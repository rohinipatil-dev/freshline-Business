"""Tests for QuantityAgent quantity phrase parsing."""

import pytest

from src.agents.quantity_agent import QuantityAgent

agent = QuantityAgent()


@pytest.mark.parametrize(
    ("phrase", "expected"),
    [
        ("2 boxes", 2.0),
        ("1 tray", 1.0),
        ("10", 10.0),
        ("a carton", 1.0),
        ("an egg tray", 1.0),
        ("three packs", 3.0),
        ("a dozen", 12.0),
        ("", 1.0),
        (None, 1.0),
        ("some tomatoes", 1.0),
        ("0 boxes", 1.0),
        # Weight-only = one pack of that size, not N boxes
        ("200 grams", 1.0),
        ("200 gms", 1.0),
        ("200g", 1.0),
        ("200 gm", 1.0),
        ("2.5 kg", 1.0),
        ("2 boxes of 200g", 2.0),
        ("make it two times", 2.0),
        ("make it 1", 1.0),
    ],
)
def test_normalize(phrase, expected):
    assert agent.normalize(phrase) == expected


def test_parse_weight_preference():
    parsed = agent.parse("200 grams")
    assert parsed.qty == 1.0
    assert parsed.weight_grams == 200.0

    parsed = agent.parse("2 boxes of 200g")
    assert parsed.qty == 2.0
    assert parsed.weight_grams == 200.0

    parsed = agent.parse("1.5 kg")
    assert parsed.qty == 1.0
    assert parsed.weight_grams == 1500.0
