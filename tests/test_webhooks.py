from __future__ import annotations

import hashlib
import hmac
import json

import pytest

from surepay.client import SurePay
from surepay.services.webhooks import WebhookVerifier, _marshal_sorted


SECRET = "tpay_test_secret"


def _make_sig(payload: dict) -> str:
    payload_copy = {k: v for k, v in payload.items() if k != "signature"}
    canonical = _marshal_sorted(payload_copy)
    return hmac.new(SECRET.encode(), canonical, hashlib.sha256).hexdigest()


def _make_body(payload: dict) -> bytes:
    return json.dumps(payload).encode("utf-8")


def test_webhook_verify_valid_signature_in_body() -> None:
    verifier = WebhookVerifier(SECRET)
    payload = {"event": "deposit.success", "id": "dep-001", "amount": 100_000}
    sig = _make_sig(payload)
    payload["signature"] = sig
    body = _make_body(payload)

    assert verifier.verify(body) is True


def test_webhook_verify_valid_signature_explicit() -> None:
    verifier = WebhookVerifier(SECRET)
    payload = {"event": "payout.success", "id": "pay-001"}
    sig = _make_sig(payload)
    body = _make_body(payload)

    assert verifier.verify(body, sig) is True


def test_webhook_verify_wrong_signature() -> None:
    verifier = WebhookVerifier(SECRET)
    payload = {"event": "deposit.success", "id": "dep-001"}
    payload["signature"] = "deadbeef"
    body = _make_body(payload)

    assert verifier.verify(body) is False


def test_webhook_verify_tampered_payload() -> None:
    verifier = WebhookVerifier(SECRET)
    payload = {"event": "deposit.success", "id": "dep-001", "amount": 100_000}
    sig = _make_sig(payload)
    payload["signature"] = sig
    payload["amount"] = 999_999_999  # tampered after signing
    body = _make_body(payload)

    assert verifier.verify(body) is False


def test_webhook_verify_missing_signature() -> None:
    verifier = WebhookVerifier(SECRET)
    payload = {"event": "deposit.success", "id": "dep-001"}
    body = _make_body(payload)

    assert verifier.verify(body) is False


def test_webhook_verify_invalid_json() -> None:
    verifier = WebhookVerifier(SECRET)
    assert verifier.verify(b"not-json") is False


def test_webhook_verify_no_secret() -> None:
    verifier = WebhookVerifier("")
    payload = {"event": "deposit.success"}
    payload["signature"] = _make_sig(payload)
    body = _make_body(payload)

    assert verifier.verify(body) is False


def test_webhook_sorted_keys() -> None:
    """Keys must be sorted alphabetically — order in the input dict is irrelevant."""
    payload_a = {"z": 1, "a": 2, "m": 3}
    payload_b = {"a": 2, "m": 3, "z": 1}
    assert _marshal_sorted(payload_a) == _marshal_sorted(payload_b)


def test_webhook_via_client(client: SurePay) -> None:
    payload = {"event": "deposit.success", "id": "dep-999"}
    sig = _make_sig(payload)
    payload["signature"] = sig
    body = _make_body(payload)

    assert client.webhooks.verify(body) is True
