from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, Optional, Type, TypeVar

from surepay._internal.signing import sign
from surepay.exceptions import SurePayException

T = TypeVar("T")

_BACKOFF_SECONDS = [1, 2, 4]


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


class HttpClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str,
        max_retries: int,
        timeout: float,
    ) -> None:
        self._api_key = api_key
        self._api_secret = api_secret or ""
        self._base_url = base_url.rstrip("/")
        self._max_retries = max_retries
        self._timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Any:
        body_bytes = json.dumps(body, separators=(",", ":")).encode("utf-8") if body is not None else b""
        return self._attempt(method, path, body_bytes, idempotency_key, 0)

    def _attempt(
        self,
        method: str,
        path: str,
        body_bytes: bytes,
        idempotency_key: Optional[str],
        n: int,
    ) -> Any:
        url = self._base_url + path
        parsed = urllib.parse.urlparse(url)

        headers: Dict[str, str] = {
            "X-API-Key": self._api_key,
            "Accept": "application/json",
        }

        if body_bytes:
            headers["Content-Type"] = "application/json"

        if self._api_secret:
            sig, ts = sign(self._api_secret, method, parsed.path, body_bytes)
            headers["X-Signature"] = sig
            headers["X-Timestamp"] = ts

        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key

        req = urllib.request.Request(
            url,
            data=body_bytes if body_bytes else None,
            headers=headers,
            method=method,
        )

        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                status = resp.status
                raw = resp.read()
        except urllib.error.HTTPError as exc:
            status = exc.code
            raw = exc.read()
            if status >= 500 and n < self._max_retries:
                _sleep(_backoff(n))
                return self._attempt(method, path, body_bytes, idempotency_key, n + 1)
            raise _parse_error(status, raw) from exc
        except OSError as exc:
            # network-level error
            if n < self._max_retries:
                _sleep(_backoff(n))
                return self._attempt(method, path, body_bytes, idempotency_key, n + 1)
            raise SurePayException(0, "network_error", str(exc)) from exc

        if status >= 500 and n < self._max_retries:
            _sleep(_backoff(n))
            return self._attempt(method, path, body_bytes, idempotency_key, n + 1)

        if status >= 400:
            raise _parse_error(status, raw)

        return _unwrap_data(raw)


def _backoff(n: int) -> float:
    return _BACKOFF_SECONDS[min(n, len(_BACKOFF_SECONDS) - 1)]


def _unwrap_data(raw: bytes) -> Any:
    try:
        envelope = json.loads(raw)
    except Exception as exc:
        raise SurePayException(0, "parse_error", f"failed to parse response: {exc}") from exc

    if "data" in envelope:
        return envelope["data"]
    return envelope


def _parse_error(status: int, raw: bytes) -> SurePayException:
    try:
        body = json.loads(raw)
        err = body.get("error", body)
        code = err.get("code", "unknown")
        message = err.get("message", raw.decode("utf-8", errors="replace"))
    except Exception:
        code = "unknown"
        message = raw.decode("utf-8", errors="replace")
    return SurePayException(status, code, message)
