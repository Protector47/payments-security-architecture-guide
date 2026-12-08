# 3. Card and payment data protection

## Rules that do not bend

- Never store CVV, full track data or PIN blocks after authorization, encrypted or not (DATA-01).
- If you store PAN, make it unreadable wherever stored (DATA-02). Volume encryption alone is not enough for most systems.
- Mask PAN on display. Last four by default, BIN and last four only for roles with a documented need (DATA-03).

## Prefer tokens

Store the provider customer ID and payment method ID. Enable network tokenization where your provider supports it. A provider token is bound to your merchant account, so a database leak does not hand out usable card numbers.

## Where PAN leaks in practice

| Leak point | Fix |
|---|---|
| Request body logging middleware | Disable body logging on payment routes. Add the scrubber as backstop. |
| Error trackers capturing request payloads | Configure field deny lists. Test with a known test PAN. |
| Support tickets and chat transcripts | DLP on the ticketing tool, macros that tell customers not to send card numbers. |
| Data warehouse exports | Drop or tokenize payment columns in the export job. |
| Staging seeded from production | Seed from synthetic data and provider test cards only. |
| Call recordings for phone payments | Pause and resume or DTMF masking. |

## Finding it

`paysec/masking.py` has a Luhn check and scrubber. Use the same logic in a read only scan of your own log index, warehouse sample or staging database. Expect only known test cards such as 4111111111111111. Anything else is an incident.

```python
from paysec.masking import scrub
for line in open("sample.log", encoding="utf-8"):
    out = scrub(line)
    if out != line:
        print(out.rstrip())
```

## Retention

Set a retention period per class: transactions, KYC documents, dispute evidence. Purge on schedule and log what was removed (DATA-05). Legal and scheme rules set the minimum. Your risk appetite should set the maximum.
