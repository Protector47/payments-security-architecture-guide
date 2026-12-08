"""Framework neutral webhook handler sketch using paysec.webhook.

Shows the order of operations from guides/07. Replace the fakes with your
provider SDK, database and queue.
"""
import json

from paysec.webhook import WebhookError, verify


def handle_request(raw_body: bytes, headers: dict, secrets: list[bytes], db, provider, queue):
    try:
        verify(headers.get("Payment-Signature", ""), raw_body, secrets)
    except WebhookError:
        return 400, "invalid signature"

    event = json.loads(raw_body)
    if event.get("livemode") is not True:
        return 200, "ignored test event"

    with db.transaction() as tx:
        if not tx.insert_ignore("webhook_events", provider="psp", event_id=event["id"]):
            return 200, "duplicate"
        # Act on provider state, not on the payload (HOOK-05).
        payment = provider.get_payment(event["data"]["payment_id"])
        queue.enqueue_in_tx(tx, "payment_state_changed", payment_id=payment["id"], status=payment["status"])
    return 200, "ok"
