# 4. Keys and secrets

Payment systems hold three kinds of secrets that matter:

1. **Provider API keys.** These move money. Treat them like production root.
2. **Webhook signing secrets.** These decide what your system believes happened.
3. **Data encryption keys.** These protect stored PAN or personal data.

## Provider API keys

- One restricted key per service, with only the permissions it needs (KEY-03). Checkout creates payment intents. It does not refund or pay out.
- Stored in a secret manager, injected at runtime, never in images or repos.
- Rotated yearly at minimum and immediately on exposure or staff exit (KEY-02).
- Usage monitored. Alert on API calls from unexpected IPs if the provider supports IP allow lists, and enable them.

## Webhook secrets

Support more than one active secret so you can rotate without downtime (HOOK-04). `paysec/webhook.py` takes a list for this reason.

Rotation steps:

1. Generate the new secret at the provider (or add a second endpoint secret).
2. Deploy with `[new, old]`.
3. Switch the provider to sign with the new secret.
4. Watch verification failures for a day.
5. Deploy with `[new]` only.

## Data encryption keys

- Root keys in KMS or HSM. Applications use envelope encryption and never see root key material (KEY-01).
- Key policy changes need two custodians (KEY-05).
- Database roles cannot call decrypt. The payments service role can, and its use is logged.

## If a provider key leaks

1. Roll the key at the provider. Do this first, even before you know the scope.
2. Deploy the new key from the secret manager.
3. Pull provider logs for the old key for the exposure window. Look for refunds, payouts, payment method changes and API calls from unknown IPs.
4. Reconcile those against your ledger.
5. File the incident and fix the leak source.

Practice this once in staging so the first time is not during an incident.
