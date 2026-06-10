from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any, Dict, Optional


class WebhookVerifier:
    def __init__(self, api_secret: str) -> None:
        self._secret = api_secret or ""

    def verify(self, body: bytes, sig: Optional[str] = None) -> bool:
        """Verify an inbound webhook payload.

        sig may come from the X-Surepay-Signature header; if omitted the
        "signature" field inside the JSON body is used instead.
        """
        if not self._secret:
            return False
        try:
            payload: Dict[str, Any] = json.loads(body)
        except Exception:
            return False

        if not sig:
            sig = payload.get("signature")
        if not sig:
            return False

        payload_copy = {k: v for k, v in payload.items() if k != "signature"}
        canonical = _marshal_sorted(payload_copy)

        computed = hmac.new(
            self._secret.encode("utf-8"),
            canonical,
            hashlib.sha256,
        ).hexdigest()

        # constant-time comparison
        return hmac.compare_digest(
            computed.encode("utf-8"),
            sig.encode("utf-8"),
        )


def _marshal_sorted(obj: Dict[str, Any]) -> bytes:
    """Produce a deterministic JSON byte string with keys sorted alphabetically.

    This mirrors the Java WebhookVerifier.marshalSorted — no whitespace,
    keys in lexicographic order at every nesting level.
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
