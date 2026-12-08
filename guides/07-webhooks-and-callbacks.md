# 7. Webhooks and callbacks

Your webhook endpoint decides whether an order is paid. Treat it as the most sensitive public endpoint you run.

## Verification order

1. Read the raw body bytes. Do not parse JSON first. Re-serialized JSON will not match the signature.
2. Parse the signature header. Reject if missing or malformed.
3. Check the signed timestamp is within tolerance (HOOK-02).
4. Compute HMAC over `timestamp + "." + raw_body` for each active secret. Constant time compare (HOOK-01).
5. Insert the event ID into a processed table with a unique constraint. If it already exists, return 200 and stop (HOOK-03).
6. For money events, fetch the object from the provider API and act on that state (HOOK-05).
7. Return 2xx quickly. Do heavy work async from a queue.

`paysec/webhook.py` implements steps 2 to 5. The header format mirrors the common `t=...,v1=...` style. Use your provider's official SDK verification function where one exists. It will track format changes.

## Return URLs are not proof (HOOK-06)

After a hosted checkout or bank redirect, the browser lands on your return URL with query parameters. The user controls those. Show a "confirming your payment" page and poll your own backend, which waits for the verified webhook or queries the provider.

## Things that go wrong

| Problem | Effect | Fix |
|---|---|---|
| Signature check skipped in one code path | Anyone marks orders paid | Single verification middleware for the route, test that unsigned events fail |
| Body parsed then re-serialized before check | All events fail, someone disables the check | Verify raw bytes |
| No timestamp check | Captured events replay forever | Tolerance window |
| Dedupe outside the side effect transaction | Crash between steps double credits | Same DB transaction |
| Test mode events accepted in production | Fake payments fulfil real orders | Check livemode or account ID |
| Endpoint returns 500 on duplicates | Provider retries forever | Return 200 for known duplicates |

## IP allow lists

Some providers publish webhook source IPs. An allow list is a reasonable extra layer. It does not replace signatures, since those lists change and some traffic passes through shared infrastructure.
