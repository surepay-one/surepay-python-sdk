from __future__ import annotations

import pytest
from unittest.mock import patch, call

from surepay.client import SurePay
from surepay.exceptions import SurePayException
from surepay.models.deposit import Deposit
from surepay.models.list_result import ListResult
from surepay.params.deposits_params import DepositsListParams
from tests.conftest import make_response, make_error_response


DEPOSIT_DATA = {
    "id": "dep-001",
    "request_id": "ORD-001",
    "status": "pending",
    "amount": 100_000,
    "currency": "VND",
    "checkout_url": "https://checkout.surepay.one/dep-001",
    "qr_code": "data:image/png;base64,abc",
    "created_at": "2026-06-10T00:00:00Z",
    "updated_at": "2026-06-10T00:00:00Z",
}

LIST_DATA = {
    "items": [DEPOSIT_DATA],
    "meta": {"total": 1, "page": 1, "page_size": 20, "total_pages": 1},
}


def test_deposits_create_success(client: SurePay) -> None:
    mock_resp = make_response(DEPOSIT_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        dep = client.deposits.create(100_000, request_id="ORD-001")

    assert isinstance(dep, Deposit)
    assert dep.id == "dep-001"
    assert dep.request_id == "ORD-001"
    assert dep.status == "pending"
    assert dep.amount == 100_000
    assert dep.checkout_url == "https://checkout.surepay.one/dep-001"


def test_deposits_create_with_idempotency_key(client: SurePay) -> None:
    mock_resp = make_response(DEPOSIT_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp) as mock_open:
        client.deposits.create(100_000, idempotency_key="idem-123")

    req = mock_open.call_args[0][0]
    assert req.get_header("Idempotency-key") == "idem-123"


def test_deposits_get_success(client: SurePay) -> None:
    mock_resp = make_response(DEPOSIT_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        dep = client.deposits.get("dep-001")

    assert dep.id == "dep-001"


def test_deposits_list_success(client: SurePay) -> None:
    mock_resp = make_response(LIST_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        result = client.deposits.list(DepositsListParams(page=1, page_size=20))

    assert isinstance(result, ListResult)
    assert result.total == 1
    assert result.page == 1
    assert len(result.items) == 1
    assert result.items[0].id == "dep-001"


def test_deposits_list_no_params(client: SurePay) -> None:
    mock_resp = make_response(LIST_DATA)
    with patch("urllib.request.urlopen", return_value=mock_resp):
        result = client.deposits.list()

    assert isinstance(result, ListResult)


def test_deposits_get_not_found(client: SurePay) -> None:
    err = make_error_response(404, "not_found", "Deposit not found")
    with patch("urllib.request.urlopen", side_effect=err):
        with pytest.raises(SurePayException) as exc_info:
            client.deposits.get("nonexistent")

    assert exc_info.value.is_not_found() is True


def test_deposits_create_rate_limit(client: SurePay) -> None:
    err = make_error_response(429, "rate_limit_exceeded", "Slow down")
    with patch("urllib.request.urlopen", side_effect=err):
        with pytest.raises(SurePayException) as exc_info:
            client.deposits.create(100_000)

    assert exc_info.value.is_rate_limit() is True


def test_deposits_create_duplicate(client: SurePay) -> None:
    err = make_error_response(409, "duplicate_request", "Duplicate idempotency key")
    with patch("urllib.request.urlopen", side_effect=err):
        with pytest.raises(SurePayException) as exc_info:
            client.deposits.create(100_000, idempotency_key="dup-key")

    assert exc_info.value.is_duplicate() is True
