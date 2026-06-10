from __future__ import annotations

import pytest
from unittest.mock import patch

from surepay.client import SurePay
from surepay.exceptions import SurePayException
from surepay.models.balance import Balance
from tests.conftest import make_response, make_error_response


BALANCE_DATA = {
    "balance": 1_000_000,
    "hold": 50_000,
    "available": 950_000,
    "currency": "VND",
}


def test_balance_get_success(client: SurePay) -> None:
    mock_resp = make_response(BALANCE_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        bal = client.balance.get()

    assert isinstance(bal, Balance)
    assert bal.balance == 1_000_000
    assert bal.hold == 50_000
    assert bal.available == 950_000
    assert bal.currency == "VND"


def test_balance_get_not_found(client: SurePay) -> None:
    err = make_error_response(404, "not_found", "Resource not found")
    with patch("urllib.request.urlopen", side_effect=err):
        with pytest.raises(SurePayException) as exc_info:
            client.balance.get()

    exc = exc_info.value
    assert exc.http_status == 404
    assert exc.code == "not_found"
    assert exc.is_not_found() is True
    assert exc.is_rate_limit() is False


def test_balance_get_rate_limit(client: SurePay) -> None:
    err = make_error_response(429, "rate_limit_exceeded", "Too many requests")
    with patch("urllib.request.urlopen", side_effect=err):
        with pytest.raises(SurePayException) as exc_info:
            client.balance.get()

    exc = exc_info.value
    assert exc.http_status == 429
    assert exc.is_rate_limit() is True
