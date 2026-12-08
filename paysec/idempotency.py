"""Idempotency keys for payment creating endpoints. Maps to TXN-03 and TXN-04.

Rules this implements:
- Key is scoped to the authenticated client, never global.
- The stored request fingerprint must match on retry. Same key with a
  different body is a client bug or an attack and gets rejected.
- A key that is still in flight returns a conflict, so two concurrent
  retries cannot both charge.
- Completed responses are replayed byte for byte until the key expires.
"""
from __future__ import annotations

import hashlib
import json
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable


class IdempotencyConflict(Exception):
    """Key in flight. Client should retry later (HTTP 409)."""


class IdempotencyMismatch(Exception):
    """Key reused with a different request (HTTP 422)."""


def fingerprint(method: str, path: str, body: dict[str, Any]) -> str:
    canon = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(f"{method.upper()} {path}\n{canon}".encode()).hexdigest()


@dataclass
class _Record:
    fp: str
    created: float
    done: bool = False
    response: Any = None


@dataclass
class IdempotencyStore:
    ttl_s: int = 24 * 3600
    now: Callable[[], float] = time.time
    _data: dict[tuple[str, str], _Record] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def run(self, client_id: str, key: str, fp: str, fn: Callable[[], Any]) -> Any:
        if not key or len(key) > 255:
            raise ValueError("idempotency key required, max 255 chars")
        k = (client_id, key)
        with self._lock:
            rec = self._data.get(k)
            if rec and self.now() - rec.created > self.ttl_s:
                rec = None
                del self._data[k]
            if rec:
                if rec.fp != fp:
                    raise IdempotencyMismatch("key reused with a different request")
                if not rec.done:
                    raise IdempotencyConflict("request with this key is in progress")
                return rec.response
            rec = _Record(fp=fp, created=self.now())
            self._data[k] = rec
        try:
            result = fn()
        except Exception:
            # Release the key so the client can retry after a clean failure.
            # If fn may have moved money before failing, record the outcome
            # instead and reconcile. Do not blindly release.
            with self._lock:
                self._data.pop(k, None)
            raise
        with self._lock:
            rec.done = True
            rec.response = result
        return result
