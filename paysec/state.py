"""Payment state machine with an explicit transition table. Maps to TXN-05.

Any transition not in the table is rejected. That one rule blocks a long
list of business logic bugs: refunding an unpaid order, capturing twice,
reopening a failed payment, refunding more than was captured.
"""
from __future__ import annotations

from dataclasses import dataclass, field

TRANSITIONS = {
    "created": {"authorized", "failed", "cancelled"},
    "authorized": {"captured", "voided", "failed"},
    "captured": {"partially_refunded", "refunded", "disputed"},
    "partially_refunded": {"partially_refunded", "refunded", "disputed"},
    "disputed": {"captured", "refunded", "chargeback_lost"},
    "refunded": set(),
    "voided": set(),
    "failed": set(),
    "cancelled": set(),
    "chargeback_lost": set(),
}


class TransitionError(Exception):
    pass


@dataclass
class Payment:
    payment_id: str
    amount_minor: int
    state: str = "created"
    captured_minor: int = 0
    refunded_minor: int = 0
    history: list[tuple[str, str]] = field(default_factory=list)

    def _move(self, new: str) -> None:
        if new not in TRANSITIONS[self.state]:
            raise TransitionError(f"{self.state} -> {new} not allowed")
        self.history.append((self.state, new))
        self.state = new

    def authorize(self) -> None:
        self._move("authorized")

    def capture(self, minor: int | None = None) -> None:
        minor = self.amount_minor if minor is None else minor
        if minor <= 0 or minor > self.amount_minor:
            raise TransitionError("capture must be > 0 and <= authorized amount")
        self._move("captured")
        self.captured_minor = minor

    def refund(self, minor: int) -> None:
        if minor <= 0:
            raise TransitionError("refund must be > 0")
        if self.refunded_minor + minor > self.captured_minor:
            raise TransitionError("refund exceeds captured amount")
        total = self.refunded_minor + minor
        self._move("refunded" if total == self.captured_minor else "partially_refunded")
        self.refunded_minor = total

    def fail(self) -> None:
        self._move("failed")
