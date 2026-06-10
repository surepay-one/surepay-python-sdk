from __future__ import annotations

import io
import json
from typing import Any, Dict, Optional
from unittest.mock import MagicMock, patch

import pytest

from surepay.client import SurePay


def make_response(data: Any, status: int = 200, meta: Optional[Dict] = None) -> MagicMock:
    """Build a mock urllib response that returns a data envelope."""
    envelope: Dict[str, Any] = {"data": data}
    if meta is not None:
        envelope["meta"] = meta
    raw = json.dumps(envelope).encode("utf-8")
    mock_resp = MagicMock()
    mock_resp.status = status
    mock_resp.read.return_value = raw
    mock_resp.__enter__ = lambda s: s
    mock_resp.__exit__ = MagicMock(return_value=False)
    return mock_resp


def make_error_response(status: int, code: str, message: str) -> MagicMock:
    """Build a mock HTTPError response."""
    import urllib.error

    raw = json.dumps({"error": {"code": code, "message": message}}).encode("utf-8")
    err = urllib.error.HTTPError(
        url="https://api.surepay.one/merchant/v1/test",
        code=status,
        msg=message,
        hdrs=None,  # type: ignore[arg-type]
        fp=io.BytesIO(raw),
    )
    err.read = lambda: raw  # type: ignore[method-assign]
    return err


@pytest.fixture
def client() -> SurePay:
    return SurePay.builder("tpay_test_key", "tpay_test_secret").build()
