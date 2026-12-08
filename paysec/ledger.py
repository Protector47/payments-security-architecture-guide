"""Minimal double entry ledger with invariants. Maps to REC-01 to REC-03.

Every posting is a balanced journal entry. Balances are derived, never
edited. Corrections are new reversing entries. The checks here are what a
nightly job should assert on your real ledger.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field


class LedgerError(Exception):
    pass


@dataclass(frozen=True)
class Line:
    account: str
    debit: int = 0
    credit: int = 0


@dataclass(frozen=True)
class Entry:
    entry_id: str
    currency: str
    lines: tuple[Line, ...]
    reverses: str | None = None


@dataclass
class Ledger:
    entries: list[Entry] = field(default_factory=list)
    _ids: set[str] = field(default_factory=set)
    # Accounts that must never go negative (customer wallets, for example).
    non_negative: set[str] = field(default_factory=set)

    def post(self, entry: Entry) -> None:
        if entry.entry_id in self._ids:
            raise LedgerError("duplicate entry id")
        if len(entry.lines) < 2:
            raise LedgerError("entry needs at least two lines")
        for ln in entry.lines:
            if ln.debit < 0 or ln.credit < 0 or (ln.debit and ln.credit) or not (ln.debit or ln.credit):
                raise LedgerError("each line is exactly one positive debit or credit")
        if sum(l.debit for l in entry.lines) != sum(l.credit for l in entry.lines):
            raise LedgerError("entry not balanced")
        if entry.reverses and entry.reverses not in self._ids:
            raise LedgerError("reversal points at unknown entry")
        projected = self.balances(entry.currency)
        for ln in entry.lines:
            projected[ln.account] += ln.credit - ln.debit
        for acct in self.non_negative:
            if projected.get(acct, 0) < 0:
                raise LedgerError(f"{acct} would go negative")
        self.entries.append(entry)
        self._ids.add(entry.entry_id)

    def balances(self, currency: str) -> defaultdict[str, int]:
        """Credit normal balances: credit minus debit per account."""
        out: defaultdict[str, int] = defaultdict(int)
        for e in self.entries:
            if e.currency != currency:
                continue
            for ln in e.lines:
                out[ln.account] += ln.credit - ln.debit
        return out

    def trial_balance_ok(self) -> bool:
        currencies = {e.currency for e in self.entries}
        return all(sum(self.balances(c).values()) == 0 for c in currencies)


def reconcile(internal: dict[str, int], provider: dict[str, int]) -> dict[str, list]:
    """Compare settled amounts by reference. Every difference is a ticket."""
    missing_internal = sorted(set(provider) - set(internal))
    missing_provider = sorted(set(internal) - set(provider))
    amount_mismatch = sorted(
        (ref, internal[ref], provider[ref])
        for ref in set(internal) & set(provider)
        if internal[ref] != provider[ref]
    )
    return {
        "missing_internal": missing_internal,
        "missing_provider": missing_provider,
        "amount_mismatch": amount_mismatch,
    }
