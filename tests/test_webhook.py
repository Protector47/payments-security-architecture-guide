import pytest

from paysec.webhook import SeenEvents, WebhookError, handle, sign, verify

SECRET = b"whsec_test_only"
BODY = b'{"id":"evt_1","type":"payment.succeeded"}'
NOW = 1_800_000_000


def hdr(ts=NOW, secret=SECRET, body=BODY):
    return f"t={ts},v1={sign(secret, ts, body)}"


def test_valid():
    assert verify(hdr(), BODY, [SECRET], now=lambda: NOW) == NOW


def test_tampered_body():
    with pytest.raises(WebhookError):
        verify(hdr(), BODY + b" ", [SECRET], now=lambda: NOW)


def test_wrong_secret():
    with pytest.raises(WebhookError):
        verify(hdr(secret=b"other"), BODY, [SECRET], now=lambda: NOW)


def test_old_timestamp_rejected():
    with pytest.raises(WebhookError):
        verify(hdr(ts=NOW - 301), BODY, [SECRET], now=lambda: NOW)


def test_future_timestamp_rejected():
    with pytest.raises(WebhookError):
        verify(hdr(ts=NOW + 301), BODY, [SECRET], now=lambda: NOW)


def test_timestamp_is_signed():
    good = sign(SECRET, NOW - 1000, BODY)
    with pytest.raises(WebhookError):
        verify(f"t={NOW},v1={good}", BODY, [SECRET], now=lambda: NOW)


@pytest.mark.parametrize("h", ["", "t=abc,v1=00", "v1=00", f"t={NOW}", f"t={NOW},v0=00"])
def test_malformed(h):
    with pytest.raises(WebhookError):
        verify(h, BODY, [SECRET], now=lambda: NOW)


def test_rotation_accepts_old_and_new():
    old, new = b"old", b"new"
    assert verify(hdr(secret=old), BODY, [new, old], now=lambda: NOW)
    assert verify(hdr(secret=new), BODY, [new, old], now=lambda: NOW)


def test_replay_deduped():
    seen = SeenEvents()
    assert handle(hdr(), BODY, "evt_1", [SECRET], seen, now=lambda: NOW) == "processed"
    assert handle(hdr(), BODY, "evt_1", [SECRET], seen, now=lambda: NOW) == "duplicate"


def test_bad_signature_does_not_mark_seen():
    seen = SeenEvents()
    with pytest.raises(WebhookError):
        handle(hdr(secret=b"x"), BODY, "evt_2", [SECRET], seen, now=lambda: NOW)
    assert handle(hdr(), BODY, "evt_2", [SECRET], seen, now=lambda: NOW) == "processed"
