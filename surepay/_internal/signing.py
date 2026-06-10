from __future__ import annotations

import hashlib
import hmac
import time
from typing import Tuple


def sign(api_secret: str, method: str, path: str, body: bytes) -> Tuple[str, str]:
    """Return (signature, timestamp) for request signing.

    signing_str = timestamp + "\\n" + METHOD + "\\n" + path + "\\n" + hex(sha256(body))
    signature   = "sha256=" + hex(hmac-sha256(secret, signing_str))
    """
    timestamp = str(int(time.time()))
    body_hash = hashlib.sha256(body).hexdigest()
    signing_str = f"{timestamp}\n{method}\n{path}\n{body_hash}"
    raw_sig = hmac.new(
        api_secret.encode("utf-8"),
        signing_str.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"sha256={raw_sig}", timestamp
