# 5. Payment API design

## The server decides the amount

The client sends what it wants to buy. The server decides what it costs.

```
POST /v1/checkout
Idempotency-Key: 0b8f6a1e-...
{ "cart_id": "cart_123" }
```

The server loads cart_123 for the authenticated user, prices it from its own catalog and promotion rules, and creates the provider payment intent with that amount. There is no `amount` field to tamper with (API-02).

Where an amount must come from the client (top up, donation, transfer), parse it strictly (API-06):

- String, not JSON number.
- Plain digits with one optional decimal point. No sign, no exponent.
- Precision checked against the currency minor unit (2 for USD and PKR, 0 for JPY, 3 for KWD).
- Greater than zero and below a per product ceiling.
- Currency from an allow list.

`paysec/money.py` implements these rules and `tests/test_money.py` has the test vectors.

## Object level authorization

Every lookup of a payment, refund, saved instrument or payout account includes the owner in the query (API-01).

```sql
SELECT * FROM payments WHERE id = $1 AND customer_id = $2;
```

Never `WHERE id = $1` followed by a check in code that someone will forget on the next endpoint.

## Idempotency

Money moving POST endpoints require `Idempotency-Key` (API-03). See [06-transaction-integrity.md](06-transaction-integrity.md) for the storage rules and `examples/openapi-payments.yaml` for the contract.

## Step up

Re-authenticate or require a second factor for:

- Adding a beneficiary or payee.
- Changing payout bank details.
- Transfers or refunds above a risk threshold.
- Exporting transaction history in bulk.

Apply 3DS or the SCA flow your region requires for card payments.

## Limits

Rate limit by account, card fingerprint, device and IP. IP alone is easy to spread across a proxy pool. Add daily value caps per account tier (API-05).

## Errors

Return a small set of generic decline messages. Keep issuer reason codes in server logs. Distinct "wrong CVC" messages are a gift to card testers (API-07).
