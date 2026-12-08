# 8. Ledger and reconciliation

If you hold customer balances, a mutable `balance` column is not enough. You need to be able to explain every unit of money.

## Double entry basics (REC-01)

Every movement is a journal entry with at least two lines, and debits equal credits. Balances are derived from entries.

Example: customer tops up 5,000 PKR, then pays a merchant 2,000 PKR.

| Entry | Debit | Credit | Amount |
|---|---|---|---|
| e1 | cash_at_provider | wallet:alice | 5000.00 |
| e2 | wallet:alice | merchant:shop | 2000.00 |

`paysec/ledger.py` enforces: balanced entries, one sided lines, unique entry IDs, reversals that point at real entries, and non negative customer accounts.

## Append only (REC-02)

- Application DB role has INSERT and SELECT on ledger tables. No UPDATE, no DELETE.
- Corrections are reversing entries that reference the original.
- `examples/ledger-schema.sql` shows the grants and constraints.

## Nightly assertions

Run these every night and page someone if they fail:

- Sum of debits equals sum of credits, per currency.
- Stored balance snapshots equal balances derived from entries.
- No customer account below zero.
- Every captured payment has a matching ledger entry, and every ledger entry for a card payment has a provider reference.

## Reconciliation (REC-03)

Import the provider settlement report daily. Match on provider reference and amount. `paysec/ledger.reconcile` returns three lists:

- `missing_internal`: provider settled it, you have no record. Often a lost webhook. Sometimes fraud.
- `missing_provider`: you recorded it, the provider did not settle. Often a timeout handled as success.
- `amount_mismatch`: fees, partial captures, FX, or a bug.

Every break gets a ticket and an owner. Breaks older than five days go on a weekly report.

## Manual matches (REC-04)

Forcing a match is how losses get hidden. Require a reason code and a second approver, and review the list weekly.
