# 2. Scope and segmentation

PCI DSS applies to every system component that stores, processes or transmits account data, plus anything connected to or able to affect those components. The cheapest control is keeping account data off your systems.

## Integration patterns, smallest scope first

| Pattern | PAN touches your servers | Your page can affect PAN entry | Notes |
|---|---|---|---|
| Full redirect to provider hosted page | No | Only via the redirect link | Smallest footprint. Protect the redirect and return handling. |
| Provider iframe or hosted fields | No | Yes, your page hosts the iframe | Script control on the parent page still matters (MON-03). |
| Provider JS that collects on your page and tokenizes | No (if done right) | Yes | Your page and every script on it is in scope for skimming risk. |
| Direct post or API with raw PAN | Yes | Yes | Full scope. Avoid unless you are a payment facilitator with a real need. |

Check the current SAQ eligibility text from the PCI SSC for the pattern you use. Eligibility criteria changed between 4.0 and 4.0.1, especially around script controls for e-commerce pages.

## Segmentation that holds up

- Payment services in their own VPC, cloud account or subscription.
- Inbound only from named callers (API gateway, internal services) on named ports.
- Outbound only to provider endpoints and required internal services. No general internet egress.
- Admin access through a bastion or identity aware proxy with MFA. PCI DSS 4.0.1 requires MFA for all access into the CDE (Req 8.4.2).
- Log pipeline receives scrubbed events. If raw request bodies can reach the SIEM, the SIEM is in scope.

## Prove it

Segmentation is a claim until tested. Run the connection tests in ARC-03 from each corporate segment. Service providers must do this every six months, merchants at least yearly (Req 11.4.5 and 11.4.6).

## What to write down

- Data flow diagram with every hop for account data, including providers and fraud tools (ARC-02).
- Inventory of in scope components.
- Provider register with responsibility split (ARC-06, [templates/provider-register.csv](../templates/provider-register.csv)).
