"""Unit tests for natural-language option selection parsing."""

from src.utils.choice_parser import looks_like_choice, parse_choice


def test_digit_choice():
    assert parse_choice("1", 5) == 1
    assert parse_choice("3", 5) == 3
    assert parse_choice("9", 5) is None


def test_number_one_voice_transcript():
    assert parse_choice("number one", 5) == 1
    assert parse_choice("Number One", 8) == 1
    assert parse_choice("option 2", 5) == 2
    assert parse_choice("the first one", 5) == 1
    assert parse_choice("second", 5) == 2
    assert parse_choice("two", 5) == 2
    assert parse_choice("Number one Option one", 6) == 1
    assert parse_choice("2 boxes of tomatoes", 5) is None


def test_looks_like_choice():
    assert looks_like_choice("number one")
    assert looks_like_choice("option 3")
    assert not looks_like_choice("2 boxes of tomatoes")
