# Payment flow security review

| Field | Value |
|---|---|
| Flow name | |
| Owner | |
| Reviewer | |
| Date | |
| Provider(s) | |
| Money direction | pay in / refund / payout / internal transfer |
| Max single amount | |
| Daily volume estimate | |

## Data flow

Attach or link the diagram. Mark every hop where account data, tokens or provider keys travel.

## Questions

| # | Question | Answer | Control |
|---|---|---|---|
| 1 | Where is the amount computed? Can the client change it? | | API-02, API-06 |
| 2 | What happens if the client or a proxy retries this call? | | API-03, TXN-03 |
| 3 | What happens if two identical requests arrive at the same millisecond? | | TXN-04, TXN-06 |
| 4 | What states can the payment be in, and which transitions are allowed? | | TXN-05 |
| 5 | What happens on provider timeout? | | TXN-07 |
| 6 | How do we learn the final outcome? Is the callback verified and deduped? | | HOOK-01 to HOOK-05 |
| 7 | Does any decision rely on a browser redirect or return URL? | | HOOK-06 |
| 8 | Which credential does this flow use, and what else can that credential do? | | KEY-03, ARC-04 |
| 9 | Does account data touch our servers, logs or analytics? | | ARC-01, MON-02 |
| 10 | Who can reverse, refund or adjust this, and who approves? | | TXN-08, FRD-03 |
| 11 | How does this show up in the ledger and in daily reconciliation? | | REC-01, REC-03 |
| 12 | What do we log, and what alert fires on abuse? | | MON-01, FRD-01 |

## Findings

| ID | Finding | Severity | Owner | Due |
|---|---|---|---|---|
| | | | | |

## Sign off

- [ ] All critical and high findings fixed or risk accepted by the named owner
- [ ] Abuse tests (retry, race, over refund, tampered amount) added to the test suite
