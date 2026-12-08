"""Inbound webhook verification: HMAC over timestamp and raw body, replay window,
event id dedupe. Maps to controls HOOK-01 to HOOK-04.

The header format mirrors the common `t=<unix>,v1=<hex>` style used by several
payment providers. Check your provider's docs for its exact format and use its
official SDK where one exists.
"""
from __future__ import annotations

import hashlib
import hmac
import time
from typing import Callable, Iterable


class WebhookError(Exception):
    pass


def sign(secret: bytes, timestamp: int, body: bytes) -> str:
    mac = hmac.new(secret, f"{timestamp}.".encode() + body, hashlib.sha256)
    return mac.hexdigest()


def parse_header(header: str) -> tuple[int, list[str]]:
    ts = None
    sigs: list[str] = []
    for part in header.split(","):
        k, _, v = part.strip().partition("=")
        if k == "t":
            if not v.isdigit():
                raise WebhookError("bad timestamp")
            ts = int(v)
        elif k == "v1" and v:
            sigs.append(v)
    if ts is None or not sigs:
        raise WebhookError("missing timestamp or signature")
    return ts, sigs


class SeenEvents:
    """In memory dedupe store. Use a database unique constraint in production."""

    def __init__(self) -> None:
        self._seen: set[str] = set()

    def add_if_new(self, event_id: str) -> bool:
        if event_id in self._seen:
            return False
        self._seen.add(event_id)
        return True


def verify(
    header: str,
    body: bytes,
    secrets: Iterable[bytes],
    tolerance_s: int = 300,
    now: Callable[[], float] = time.time,
) -> int:
    """Return the signed timestamp if any active secret matches.

    `secrets` is a list so you can rotate: accept old and new for a short
    overlap, then drop the old one.
    """
    ts, sigs = parse_header(header)
    if abs(now() - ts) > tolerance_s:
        raise WebhookError("timestamp outside tolerance")
    for secret in secrets:
        expected = sign(secret, ts, body)
        if any(hmac.compare_digest(expected, s) for s in sigs):
            return ts
    raise WebhookError("signature mismatch")


def handle(
    header: str,
    body: bytes,
    event_id: str,
    secrets: Iterable[bytes],
    seen: SeenEvents,
    now: Callable[[], float] = time.time,
) -> str:
    """Verify, then dedupe. Returns 'processed' or 'duplicate'.

    A verified webhook is a hint that something changed. For money movement,
    fetch the object from the provider API and act on that state (HOOK-05).
    """
    verify(header, body, secrets, now=now)
    if not seen.add_if_new(event_id):
        return "duplicate"
    return "processed"
