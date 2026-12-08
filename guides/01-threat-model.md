# 1. Payment system threat model

Start here before you pick controls. Payment systems fail in predictable places. The list below is what we see in reviews and incident reports, in rough order of how much money it costs.

## Assets

- Money movement capability: provider secret keys, payout APIs, back office adjustment screens.
- Account data: PAN, expiry, cardholder name. Sensitive authentication data (CVV, track, PIN) must never be stored.
- Ledger integrity: balances, refund totals, settlement records.
- Customer trust signals: saved instruments, beneficiaries, payout bank details.

## Actors

| Actor | Typical goal | Usual entry point |
|---|---|---|
| Card tester | Validate stolen cards | Checkout, add card, donation forms |
| Account taker | Drain wallet or merchant balance | Credential stuffing, SIM swap, session theft |
| Abusive customer | Free goods, double refunds | Business logic in checkout and refund flows |
| Skimmer group | Harvest PAN at entry | Third party JavaScript on payment pages |
| Insider | Divert payouts, hide losses | Back office tools, manual adjustments, recon overrides |
| Opportunist with a leaked key | Refunds or payouts to themselves | Keys in repos, CI logs, vendor tickets |

## Where it breaks

1. **Trusting the client.** Amount, currency, discount or "status=paid" taken from the browser. Controls: API-02, API-06, HOOK-06.
2. **Retries and races.** Duplicate charges, double credits, double spend on a wallet. Controls: API-03, TXN-03, TXN-04, TXN-06, HOOK-03.
3. **Broken state handling.** Refund before capture, over refund, timeouts treated as failure. Controls: TXN-05, TXN-07.
4. **Unauthenticated callbacks.** Webhook endpoints that accept any JSON. Controls: HOOK-01 to HOOK-05.
5. **Over privileged keys.** One secret key that can refund and pay out, held by the web app. Controls: ARC-04, KEY-02, KEY-03.
6. **Scope creep.** PAN in logs, analytics and staging. Controls: ARC-01, DATA-06, MON-02.
7. **Payout takeover.** Beneficiary change after account takeover. Controls: API-04, FRD-02.
8. **Insider paths.** Manual adjustments and forced recon matches. Controls: TXN-08, REC-02, REC-04.

## How to use this

For each new flow, walk the diagram and ask the eight questions above at every arrow. Record answers in [templates/payment-flow-review.md](../templates/payment-flow-review.md).
