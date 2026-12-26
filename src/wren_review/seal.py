"""Canonical seal helpers used by the review kit."""

from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_json(value: Any) -> str:
    """Return stable JSON text for deterministic SHA-256 sealing."""

    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def seal(value: Any) -> str:
    return sha256_text(canonical_json(value))


def packet(protocol: str, payload: dict[str, Any]) -> dict[str, Any]:
    body = {"protocol": protocol, "payload": payload}
    body["seal"] = seal(body)
    return body



def verify_claim(value: Any, *, protocol: str, anchor: str, validate_payload) -> dict[str, Any]:
    """Return payload only if externally anchored integrity AND domain validation pass.

    The validator is supplied by the calling domain, not by the untrusted packet.
    A checksum cannot authenticate provenance or certify semantic truth.
    """
    import hmac
    if type(value) is not dict or set(value) != {"protocol","payload","seal"}:
        raise ValueError("invalid packet envelope")
    if value["protocol"] != protocol or type(value["payload"]) is not dict:
        raise ValueError("invalid packet protocol or payload")
    if type(anchor) is not str or type(value["seal"]) is not str:
        raise ValueError("invalid anchor")
    computed=seal({"protocol":protocol,"payload":value["payload"]})
    if not hmac.compare_digest(computed,anchor) or not hmac.compare_digest(value["seal"],anchor):
        raise ValueError("integrity mismatch")
    if validate_payload(value["payload"]) is not True:
        raise ValueError("semantic claim not supported")
    return value["payload"]
