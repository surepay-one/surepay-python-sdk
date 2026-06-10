from __future__ import annotations

import hashlib
import hmac
import re
import time
from unittest.mock import patch

from surepay._internal.signing import sign


SECRET = "my_test_secret"
METHOD = "POST"
PATH = "/merchant/v1/deposits"
BODY = b'{"amount":100000}'


def test_sign_returns_sha256_prefix() -> None:
    sig, ts = sign(SECRET, METHOD, PATH, BODY)
    assert sig.startswith("sha256=")


def test_sign_timestamp_is_unix_seconds() -> None:
    before = int(time.time())
    _, ts = sign(SECRET, METHOD, PATH, BODY)
    after = int(time.time())
    assert before <= int(ts) <= after


def test_sign_correctness() -> None:
    """Verify the exact HMAC value against a hand-computed reference."""
    fixed_ts = "1717977600"
    body_hash = hashlib.sha256(BODY).hexdigest()
    signing_str = f"{fixed_ts}\n{METHOD}\n{PATH}\n{body_hash}"
    expected_raw = hmac.new(
        SECRET.encode("utf-8"),
        signing_str.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    expected_sig = f"sha256={expected_raw}"

    with patch("surepay._internal.signing.time") as mock_time:
        mock_time.time.return_value = int(fixed_ts)
        sig, ts = sign(SECRET, METHOD, PATH, BODY)

    assert ts == fixed_ts
    assert sig == expected_sig


def test_sign_empty_body() -> None:
    sig, ts = sign(SECRET, "GET", "/balance", b"")
    assert sig.startswith("sha256=")
    # Must still produce a valid hex string after the prefix
    hex_part = sig[len("sha256="):]
    assert re.fullmatch(r"[0-9a-f]{64}", hex_part)


def test_sign_different_secrets_produce_different_sigs() -> None:
    sig1, _ = sign("secret_a", METHOD, PATH, BODY)
    sig2, _ = sign("secret_b", METHOD, PATH, BODY)
    assert sig1 != sig2


def test_sign_different_bodies_produce_different_sigs() -> None:
    sig1, _ = sign(SECRET, METHOD, PATH, b'{"amount":100}')
    sig2, _ = sign(SECRET, METHOD, PATH, b'{"amount":200}')
    assert sig1 != sig2
