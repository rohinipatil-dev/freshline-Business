"""Parse chef replies that pick a numbered option (text or voice transcript)."""

from __future__ import annotations

import re

_CARDINALS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
}

_ORDINALS = {
    "first": 1,
    "second": 2,
    "third": 3,
    "fourth": 4,
    "fifth": 5,
    "sixth": 6,
    "seventh": 7,
    "eighth": 8,
    "ninth": 9,
    "tenth": 10,
    "1st": 1,
    "2nd": 2,
    "3rd": 3,
    "4th": 4,
    "5th": 5,
    "6th": 6,
    "7th": 7,
    "8th": 8,
    "9th": 9,
    "10th": 10,
}

_WORD_TO_N = {**_CARDINALS, **_ORDINALS}
_WORD_ALT = "|".join(sorted(_WORD_TO_N, key=len, reverse=True))

# Whole-message choice patterns (voice transcripts like "number one").
_CHOICE_RE = re.compile(
    rf"""
    ^\s*
    (?:please\s+|i\s+(?:want|choose|pick|select)\s+|go\s+with\s+)?
    (?:
        (?:number|option|choice|select|pick)\s+
        (?:(?P<label_word>{_WORD_ALT})|(?P<label_digit>\d+))
      | (?:the\s+)?(?P<ordinal>{_WORD_ALT})(?:\s+(?:one|option|choice))?
      | (?P<bare_digit>\d+)
      | (?P<bare_word>{_WORD_ALT})
    )
    \s*(?:please|thanks|thank\s+you)?\s*
    [!.]?
    \s*$
    """,
    re.I | re.VERBOSE,
)

# Voice sometimes repeats the pick: "Number one Option one"
_REPEATED_CHOICE_RE = re.compile(
    rf"""
    ^\s*
    (?:(?:number|option|choice|select|pick)\s+(?:{_WORD_ALT}|\d+)\s*){{1,4}}
    \s*$
    """,
    re.I | re.VERBOSE,
)

_FIRST_LABELED = re.compile(
    rf"(?:number|option|choice|select|pick)\s+(?:(?P<word>{_WORD_ALT})|(?P<digit>\d+))",
    re.I,
)


def _clamp(n: int, max_n: int) -> int | None:
    return n if 1 <= n <= max_n else None


def _from_match(m: re.Match, max_n: int) -> int | None:
    for key in ("label_digit", "bare_digit", "digit"):
        if key in m.re.groupindex and m.group(key):
            return _clamp(int(m.group(key)), max_n)
    for key in ("label_word", "ordinal", "bare_word", "word"):
        if key in m.re.groupindex and m.group(key):
            return _clamp(_WORD_TO_N[m.group(key).lower()], max_n)
    return None


def parse_choice(text: str, max_n: int) -> int | None:
    """Return 1..max_n if the whole message is picking that option, else None.

    Accepts: "1", "number one", "option 2", "the first one", "two",
    and repeated voice phrases like "Number one Option one".
    Rejects longer orders like "2 boxes of tomatoes".
    """
    raw = (text or "").strip().lower()
    if not raw or max_n < 1:
        return None

    m = _CHOICE_RE.match(raw)
    if m:
        return _from_match(m, max_n)

    if _REPEATED_CHOICE_RE.match(raw):
        first = _FIRST_LABELED.search(raw)
        if first:
            return _from_match(first, max_n)

    return None


def looks_like_choice(text: str) -> bool:
    """True when the message is a failed/short selection attempt."""
    raw = (text or "").strip()
    if not raw or len(raw) > 48:
        return False
    return parse_choice(raw, 99) is not None or bool(
        re.search(r"\b(number|option|choice|first|second|third)\b", raw, re.I)
    )
