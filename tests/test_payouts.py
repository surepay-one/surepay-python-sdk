from __future__ import annotations

import pytest
from unittest.mock import patch

from surepay.client import SurePay
from surepay.exceptions import SurePayException
from surepay.models.list_result import ListResult
from surepay.models.payout import Payout
from surepay.params.payouts_params import PayoutsListParams
from tests.conftest import make_response, make_error_response


PAYOUT_DATA = {
    "id": "pay-001",
    "status": "pending",
    "amount": 500_000,
    "currency": "VND",
    "bank_code": "VCB",
    "bank_account": "1234567890",
    "account_name": "NGUYEN VAN A",
    "memo": "Salary June",
    "created_at": "2026-06-10T00:00:00Z",
    "updated_at": "2026-06-10T00:00:00Z",
}

LIST_DATA = {
    "items": [PAYOUT_DATA],
    "meta": {"total": 1, "page": 1, "page_size": 20, "total_pages": 1},
}


def test_payouts_create_success(client: SurePay) -> None:
    mock_resp = make_response(PAYOUT_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        pay = client.payouts.create(
            500_000, "VCB", "1234567890", "NGUYEN VAN A", "Salary June"
        )

    assert isinstance(pay, Payout)
    assert pay.id == "pay-001"
    assert pay.bank_code == "VCB"
    assert pay.bank_account == "1234567890"
    assert pay.account_name == "NGUYEN VAN A"
    assert pay.memo == "Salary June"


def test_payouts_create_with_idempotency_key(client: SurePay) -> None:
    mock_resp = make_response(PAYOUT_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp) as mock_open:
        client.payouts.create(
            500_000, "VCB", "1234567890", "NGUYEN VAN A", "Salary June",
            idempotency_key="pay-idem-001",
        )

    req = mock_open.call_args[0][0]
    assert req.get_header("Idempotency-key") == "pay-idem-001"


def test_payouts_get_success(client: SurePay) -> None:
    mock_resp = make_response(PAYOUT_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        pay = client.payouts.get("pay-001")

    assert pay.id == "pay-001"


def test_payouts_list_success(client: SurePay) -> None:
    mock_resp = make_response(LIST_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        result = client.payouts.list(PayoutsListParams(page=1, page_size=20))

    assert isinstance(result, ListResult)
    assert result.total == 1
    assert len(result.items) == 1
    assert result.items[0].id == "pay-001"


def test_payouts_list_no_params(client: SurePay) -> None:
    mock_resp = make_response(LIST_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        result = client.payouts.list()

    assert isinstance(result, ListResult)


def test_payouts_get_not_found(client: SurePay) -> None:
    err = make_error_response(404, "not_found", "Payout not found")
    with patch("urllib.request.urlopen", side_effect=err):
        with pytest.raises(SurePayException) as exc_info:
            client.payouts.get("nonexistent")

    assert exc_info.value.is_not_found() is True


def test_payouts_create_insufficient_balance(client: SurePay) -> None:
    err = make_error_response(422, "insufficient_balance", "Insufficient balance")
    with patch("urllib.request.urlopen", side_effect=err):
        with pytest.raises(SurePayException) as exc_info:
            client.payouts.create(999_999_999, "VCB", "1234567890", "A", "memo")

    assert exc_info.value.is_insufficient_balance() is True


def test_payouts_create_rate_limit(client: SurePay) -> None:
    err = make_error_response(429, "rate_limit_exceeded", "Too many requests")
    with patch("urllib.request.urlopen", side_effect=err):
        with pytest.raises(SurePayException) as exc_info:
            client.payouts.create(100_000, "VCB", "1234567890", "A", "memo")

    assert exc_info.value.is_rate_limit() is True
