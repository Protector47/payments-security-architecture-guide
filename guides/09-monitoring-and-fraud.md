# 9. Monitoring and fraud signals

## Events to log (MON-01)

| Event | Fields |
|---|---|
| payment.authz_denied | actor, object_id, object_type, route |
| webhook.verify_failed | source_ip, reason (bad_sig, stale, malformed), endpoint |
| idempotency.conflict / mismatch | client_id, key hash, route |
| payment.declined | account_id, card_fingerprint, device_id, ip, decline_code (server only) |
| refund.created | actor, payment_id, amount, currency, original_method_match |
| payout_account.changed | actor, merchant_id, step_up_used, old/new account hash |
| ledger.manual_adjustment | maker, checker, amount, currency, reason_code |
| recon.manual_match | maker, checker, reference, reason_code |

Never log raw PAN, CVV or full request bodies (MON-02).

## Detections

Write these in your SIEM language. The logic is what matters.

**Card testing (FRD-01)**

- More than 10 declines per account or device in 10 minutes.
- More than 5 distinct card fingerprints per device or IP in 1 hour.
- Authorization attempts under a small amount (for example 1.00 in local currency) spiking above baseline.

**Webhook probing**

- More than 20 `webhook.verify_failed` per source IP in 10 minutes.
- Any `webhook.verify_failed` with reason `bad_sig` from an IP in the provider published range. That points at a secret mismatch or rotation problem, not an attacker.

**Payout takeover (FRD-02)**

- `payout_account.changed` followed by a payout request within 24 hours.
- Payout account change without `step_up_used = true`.

**Refund abuse (FRD-03)**

- `refund.created` with `original_method_match = false`.
- Refund count per agent per day above that agent's 30 day p95.

**Insider (TXN-08, REC-04)**

- Manual adjustment where maker equals checker (should be impossible, so alert if seen).
- Manual matches per week above baseline.

## Payment page integrity (MON-03)

- Inventory every script on payment pages with an owner and justification.
- Set a CSP that lists allowed script sources. Use SRI for static third party scripts.
- Run change detection on the payment page content and security headers, and alert on any change that did not come from a deploy.

## Incident runbooks (MON-04)

Keep short runbooks for: provider key exposure, webhook secret exposure, skimming detected, duplicate charge bug, and reconciliation gap above threshold. Each lists the first three actions, who to call at the provider and acquirer, and how to pause payouts.
