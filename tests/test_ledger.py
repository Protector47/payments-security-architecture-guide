import pytest

from paysec.ledger import Entry, Ledger, LedgerError, Line, reconcile


def entry(i, debit_acct, credit_acct, amt, cur="PKR", reverses=None):
    return Entry(i, cur, (Line(debit_acct, debit=amt), Line(credit_acct, credit=amt)), reverses)


def test_balanced_posts_and_trial_balance():
    lg = Ledger()
    lg.post(entry("e1", "cash", "wallet:alice", 5000))
    lg.post(entry("e2", "wallet:alice", "merchant:shop", 2000))
    assert lg.balances("PKR")["wallet:alice"] == 3000
    assert lg.trial_balance_ok()


def test_unbalanced_rejected():
    with pytest.raises(LedgerError):
        Ledger().post(Entry("e", "PKR", (Line("a", debit=10), Line("b", credit=9))))


def test_line_must_be_one_side():
    with pytest.raises(LedgerError):
        Ledger().post(Entry("e", "PKR", (Line("a", debit=10, credit=10), Line("b", credit=0, debit=0))))


def test_duplicate_entry_id_rejected():
    lg = Ledger()
    lg.post(entry("e1", "cash", "w", 1))
    with pytest.raises(LedgerError):
        lg.post(entry("e1", "cash", "w", 1))


def test_wallet_cannot_go_negative():
    lg = Ledger(non_negative={"wallet:alice"})
    lg.post(entry("e1", "cash", "wallet:alice", 1000))
    with pytest.raises(LedgerError):
        lg.post(entry("e2", "wallet:alice", "merchant:shop", 1001))
    assert lg.balances("PKR")["wallet:alice"] == 1000


def test_reversal_must_reference_existing():
    lg = Ledger()
    with pytest.raises(LedgerError):
        lg.post(entry("r1", "w", "cash", 5, reverses="nope"))
    lg.post(entry("e1", "cash", "w", 5))
    lg.post(entry("r1", "w", "cash", 5, reverses="e1"))
    assert lg.balances("PKR")["w"] == 0


def test_reconcile_reports_all_breaks():
    out = reconcile({"r1": 100, "r2": 200, "r4": 50}, {"r1": 100, "r2": 250, "r3": 75})
    assert out == {
        "missing_internal": ["r3"],
        "missing_provider": ["r4"],
        "amount_mismatch": [("r2", 200, 250)],
    }
