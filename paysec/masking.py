"""PAN handling helpers. Maps to DATA-03 and MON-02.

Display masking keeps at most the first six and last four digits (PCI DSS
3.4.1 allows BIN and last four as the maximum for most roles). The log
scrubber is a last line of defence. The real control is never letting a PAN
reach a logger in the first place.
"""
from __future__ import annotations

import re

_CANDIDATE = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")


def luhn_ok(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def mask_pan(pan: str, keep_first: int = 0) -> str:
    digits = re.sub(r"\D", "", pan)
    if not 13 <= len(digits) <= 19:
        raise ValueError("not a PAN length")
    keep_first = min(keep_first, 6)
    hidden = len(digits) - keep_first - 4
    return digits[:keep_first] + "*" * hidden + digits[-4:]


def scrub(text: str) -> str:
    """Replace Luhn valid 13 to 19 digit runs with a masked form."""

    def repl(m: re.Match[str]) -> str:
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and luhn_ok(digits):
            return "[PAN:" + mask_pan(digits) + "]"
        return m.group(0)

    return _CANDIDATE.sub(repl, text)
