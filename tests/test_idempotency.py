import threading

import pytest

from paysec.idempotency import (
    IdempotencyConflict, IdempotencyMismatch, IdempotencyStore, fingerprint,
)

BODY = {"amount": "10.00", "currency": "USD", "order": "o-1"}


def test_replay_returns_same_response_and_runs_once():
    s = IdempotencyStore()
    calls = []
    fp = fingerprint("POST", "/payments", BODY)
    r1 = s.run("client-a", "k1", fp, lambda: calls.append(1) or {"id": "pay_1"})
    r2 = s.run("client-a", "k1", fp, lambda: calls.append(1) or {"id": "pay_2"})
    assert r1 == r2 == {"id": "pay_1"}
    assert len(calls) == 1


def test_same_key_different_body_rejected():
    s = IdempotencyStore()
    s.run("c", "k", fingerprint("POST", "/payments", BODY), lambda: 1)
    other = dict(BODY, amount="1000.00")
    with pytest.raises(IdempotencyMismatch):
        s.run("c", "k", fingerprint("POST", "/payments", other), lambda: 2)


def test_key_scoped_per_client():
    s = IdempotencyStore()
    fp = fingerprint("POST", "/payments", BODY)
    assert s.run("a", "k", fp, lambda: "a") == "a"
    assert s.run("b", "k", fp, lambda: "b") == "b"


def test_fingerprint_key_order_independent():
    assert fingerprint("post", "/p", {"a": 1, "b": 2}) == fingerprint("POST", "/p", {"b": 2, "a": 1})


def test_concurrent_retry_gets_conflict():
    s = IdempotencyStore()
    fp = fingerprint("POST", "/payments", BODY)
    started, release = threading.Event(), threading.Event()
    results = []

    def slow():
        started.set()
        release.wait(5)
        return "charged"

    t = threading.Thread(target=lambda: results.append(s.run("c", "k", fp, slow)))
    t.start()
    started.wait(5)
    with pytest.raises(IdempotencyConflict):
        s.run("c", "k", fp, lambda: "charged twice")
    release.set()
    t.join()
    assert results == ["charged"]


def test_failure_releases_key():
    s = IdempotencyStore()
    fp = fingerprint("POST", "/payments", BODY)

    def boom():
        raise RuntimeError("provider timeout before submit")

    with pytest.raises(RuntimeError):
        s.run("c", "k", fp, boom)
    assert s.run("c", "k", fp, lambda: "ok") == "ok"


def test_expiry():
    t = [0.0]
    s = IdempotencyStore(ttl_s=10, now=lambda: t[0])
    fp = fingerprint("POST", "/payments", BODY)
    s.run("c", "k", fp, lambda: 1)
    t[0] = 11
    assert s.run("c", "k", fp, lambda: 2) == 2


@pytest.mark.parametrize("key", ["", "x" * 256])
def test_key_required_and_bounded(key):
    with pytest.raises(ValueError):
        IdempotencyStore().run("c", key, "fp", lambda: 1)
