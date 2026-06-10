from __future__ import annotations

from typing import Optional

from surepay._internal.http import HttpClient
from surepay.models.deposit import Deposit
from surepay.models.list_result import ListResult
from surepay.params.deposits_params import DepositsListParams


def _parse_deposit(data: dict) -> Deposit:
    return Deposit(
        id=data.get("id", ""),
        request_id=data.get("request_id"),
        status=data.get("status", ""),
        amount=int(data.get("amount", 0)),
        currency=str(data.get("currency", "")),
        checkout_url=data.get("checkout_url"),
        qr_code=data.get("qr_code"),
        created_at=data.get("created_at"),
        updated_at=data.get("updated_at"),
    )


def _parse_list(envelope: dict) -> ListResult[Deposit]:
    items = [_parse_deposit(d) for d in envelope.get("items", envelope) if isinstance(d, dict)]
    meta = envelope.get("meta", {})
    return ListResult(
        items=items,
        total=int(meta.get("total", len(items))),
        page=int(meta.get("page", 1)),
        page_size=int(meta.get("page_size", len(items))),
        total_pages=int(meta.get("total_pages", 1)),
    )


class DepositsService:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(self, params: Optional[DepositsListParams] = None) -> ListResult[Deposit]:
        qs = params.to_query_string() if params else ""
        data = self._http.request("GET", f"/deposits{qs}")
        return _parse_list(data)

    def create(
        self,
        amount: int,
        *,
        request_id: Optional[str] = None,
        sender_bank_id: Optional[str] = None,
        sender_bank_name: Optional[str] = None,
        sender_account: Optional[str] = None,
        sender_name: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Deposit:
        body: dict = {"amount": amount}
        if request_id is not None:
            body["request_id"] = request_id
        if sender_bank_id is not None:
            body["sender_bank_id"] = sender_bank_id
        if sender_bank_name is not None:
            body["sender_bank_name"] = sender_bank_name
        if sender_account is not None:
            body["sender_account"] = sender_account
        if sender_name is not None:
            body["sender_name"] = sender_name
        data = self._http.request("POST", "/deposits", body=body, idempotency_key=idempotency_key)
        return _parse_deposit(data)

    def get(self, deposit_id: str) -> Deposit:
        data = self._http.request("GET", f"/deposits/{deposit_id}")
        return _parse_deposit(data)
