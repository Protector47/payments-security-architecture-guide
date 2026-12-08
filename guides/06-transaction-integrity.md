# 6. Transaction integrity

This is where most real money is lost. None of it needs a clever attacker. Retries, races and missing states do it for you.

## Money representation (TXN-01, TXN-02)

- Integer minor units plus currency. No floats in code, schema or JSON.
- Round once, at the end, with a documented rule. `paysec/money.py` uses half even for FX.
- When splitting (fees, marketplace shares), allocate the remainder explicitly so the parts add up to the whole.

## Idempotency (TXN-03, TXN-04)

`paysec/idempotency.py` shows the rules:

1. Key scoped to the authenticated client.
2. Stored with a fingerprint of method, path and canonical body.
3. Same key, different body: reject with 422.
4. Same key, still in flight: reject with 409.
5. Same key, completed: replay the stored response.
6. Expire after a fixed window (24 hours is common).

In production the record lives in your database with a unique constraint on `(client_id, idempotency_key)`, inserted in the same transaction that creates the payment row, before the provider call. Pass your own key through to the provider as its idempotency key, so a retry after a timeout cannot create a second provider charge.

## State machine (TXN-05)

Define transitions in a table and reject anything else. `paysec/state.py`:

```
created -> authorized | failed | cancelled
authorized -> captured | voided | failed
captured -> partially_refunded | refunded | disputed
partially_refunded -> partially_refunded | refunded | disputed
disputed -> captured | refunded | chargeback_lost
```

Track captured and refunded totals on the payment, and check `refunded + new_refund <= captured` inside the same locked transaction.

## Balances and races (TXN-06)

Wrong:

```python
bal = db.get_balance(wallet)
if bal >= amount:
    db.set_balance(wallet, bal - amount)   # two requests both pass the check
```

Right, conditional update:

```sql
UPDATE wallets SET balance = balance - $1
WHERE id = $2 AND balance >= $1
RETURNING balance;
-- zero rows means insufficient funds
```

Or a ledger with a non negative constraint on customer accounts (`paysec/ledger.py`).

Test it: 50 parallel withdrawals of the full balance in staging. Exactly one succeeds.

## Timeouts (TXN-07)

A provider timeout means you do not know. Mark the payment pending. Retry with the same provider idempotency key, or wait for the webhook, or query the provider. Never retry with a new reference.

## Back office (TXN-08)

Manual adjustments and payouts need maker and checker. The approver cannot be the requester, and both identities go in the audit log.
