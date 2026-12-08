<p align="center">
  <img src="assets/banner.svg" alt="Payments Security Architecture" width="100%">
</p>

<p align="center">
  <a href="https://github.com/Protector47/payments-security-architecture-guide/actions/workflows/ci.yml"><img src="https://github.com/Protector47/payments-security-architecture-guide/actions/workflows/ci.yml/badge.svg" alt="ci"></a>
  <img src="https://img.shields.io/badge/controls-51-1f8a5b" alt="51 controls">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT">
</p>

# Payments Security Architecture Guide

Design and review notes for teams that build card payments, wallets, top ups, refunds and payouts. Written from AppSec reviews of payment flows in banking and e-commerce.

Most payment losses do not come from broken crypto. They come from a short list of design mistakes: amounts taken from the client, retries without idempotency, balance updates without locks, webhooks that are not verified, return URLs treated as proof of payment, and one provider key that can do everything. This repo covers those, plus the PCI DSS scope decisions that decide how much of your estate is in the blast radius.

What is here:

- **51 controls** in [`controls/controls.yaml`](controls/controls.yaml). Each has a rationale, how to implement it, and a verify step you can run. PCI DSS v4.0.1 requirement numbers are noted where they apply.
- **9 guides**: threat model, scope and segmentation, data protection, keys, API design, transaction integrity, webhooks, ledger and reconciliation, monitoring and fraud signals.
- **Reference code** in [`paysec/`](paysec/) with 67 tests: strict money parsing in minor units, idempotency keys with request binding and in flight conflict, an explicit payment state machine, webhook HMAC verification with replay window and secret rotation, a double entry ledger with invariants and reconciliation, and PAN masking plus a log scrubber.
- **Examples**: an OpenAPI contract for payment endpoints, an append only ledger schema for PostgreSQL, and a webhook handler sketch.
- **Templates**: payment flow review, data flow inventory, key inventory, provider register.

## Quick start

```bash
git clone https://github.com/Protector47/payments-security-architecture-guide.git
cd payments-security-architecture-guide
pip install -r requirements.txt
python -m pytest -q
python scripts/validate_catalog.py
```

Reviewing a flow? Start with [guides/01-threat-model.md](guides/01-threat-model.md), then fill in [templates/payment-flow-review.md](templates/payment-flow-review.md).

## Control families

| Prefix | Area | Count |
|---|---|---|
| ARC | Architecture and PCI scope | 6 |
| DATA | Card and payment data protection | 6 |
| KEY | Keys, secrets and TLS | 5 |
| API | Payment API design | 7 |
| TXN | Transaction integrity | 8 |
| HOOK | Webhooks and callbacks | 6 |
| FRD | Fraud and abuse | 5 |
| REC | Ledger and reconciliation | 4 |
| MON | Monitoring and response | 4 |

Severity split: 10 critical, 29 high, 12 medium.

## Guides

1. [Threat model](guides/01-threat-model.md)
2. [Scope and segmentation](guides/02-scope-and-segmentation.md)
3. [Card and payment data protection](guides/03-data-protection.md)
4. [Keys and secrets](guides/04-key-management.md)
5. [Payment API design](guides/05-payment-api-design.md)
6. [Transaction integrity](guides/06-transaction-integrity.md)
7. [Webhooks and callbacks](guides/07-webhooks-and-callbacks.md)
8. [Ledger and reconciliation](guides/08-ledger-and-reconciliation.md)
9. [Monitoring and fraud signals](guides/09-monitoring-and-fraud.md)

## The ten checks I would run first

If you only have a day, test these in your own staging environment:

1. Change the amount in a checkout request. The charge must use the server price. (API-02)
2. Send the same create payment request twice with one idempotency key, then 20 times in parallel. One charge. (API-03, TXN-04)
3. Withdraw the full wallet balance from 50 parallel requests. One succeeds. (TXN-06)
4. Refund before capture, and refund more than captured. Both rejected. (TXN-05)
5. Post an unsigned and a wrongly signed webhook. Both rejected, nothing changes. (HOOK-01)
6. Replay a valid webhook twice and once after the tolerance window. One side effect. (HOOK-02, HOOK-03)
7. Hit the success return URL for an unpaid order. Order stays unpaid. (HOOK-06)
8. Request another user's payment and saved card by ID. 403 or 404. (API-01)
9. Search logs for Luhn valid card numbers. Only test cards. (MON-02)
10. List provider keys and their permissions. Checkout cannot refund or pay out. (KEY-03)

## Reference code

The code in `paysec/` is small on purpose. It is there to make the rules concrete and testable, not to be imported into production as is. Use your provider's SDK for signature verification and your database for idempotency and dedupe storage.

```
paysec/money.py        integer minor units, strict parsing, single rounding
paysec/idempotency.py  client scoped keys, request fingerprint, in flight conflict
paysec/state.py        transition table, capture and refund totals
paysec/webhook.py      HMAC over timestamp and raw body, tolerance, rotation, dedupe
paysec/ledger.py       balanced entries, non negative accounts, reconciliation
paysec/masking.py      PAN masking, Luhn, log scrubber
```

## Repo layout

```
controls/controls.yaml   control catalog
guides/                  9 guides
paysec/                  reference implementations
tests/                   pytest suite (67 tests)
examples/                OpenAPI contract, ledger schema, webhook handler
templates/               review template and inventories
scripts/                 catalog validator, link checker
```

## Scope

Written for teams designing and reviewing payment systems they own or are responsible for. It is not a PCI DSS compliance substitute. Use it alongside the standard, your QSA and your provider's documentation.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).

---

Maintained by [Protector47](https://github.com/Protector47) · https://www.protector47.com/
