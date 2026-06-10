from __future__ import annotations

from typing import Optional

from surepay._internal.http import HttpClient
from surepay.models.list_result import ListResult
from surepay.models.payout import Payout
from surepay.params.payouts_params import PayoutsListParams


def _parse_payout(data: dict) -> Payout:
    return Payout(
        id=data.get("id", ""),
        status=data.get("status", ""),
        amount=int(data.get("amount", 0)),
        currency=str(data.get("currency", "")),
        bank_code=data.get("bank_code", ""),
        bank_account=data.get("bank_account", ""),
        account_name=data.get("account_name", ""),
        memo=data.get("memo", ""),
        created_at=data.get("created_at"),
        updated_at=data.get("updated_at"),
    )


def _parse_list(envelope: dict) -> ListResult[Payout]:
    items = [_parse_payout(d) for d in envelope.get("items", envelope) if isinstance(d, dict)]
    meta = envelope.get("meta", {})
    return ListResult(
        items=items,
        total=int(meta.get("total", len(items))),
        page=int(meta.get("page", 1)),
        page_size=int(meta.get("page_size", len(items))),
        total_pages=int(meta.get("total_pages", 1)),
    )


class PayoutsService:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(self, params: Optional[PayoutsListParams] = None) -> ListResult[Payout]:
        qs = params.to_query_string() if params else ""
        data = self._http.request("GET", f"/payouts{qs}")
        return _parse_list(data)

    def create(
        self,
        amount: int,
        bank_code: str,
        bank_account: str,
        account_name: str,
        memo: str,
        *,
        bank_name: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Payout:
        body: dict = {
            "amount": amount,
            "bank_code": bank_code,
            "bank_account": bank_account,
            "account_name": account_name,
            "memo": memo,
        }
        if bank_name is not None:
            body["bank_name"] = bank_name
        data = self._http.request("POST", "/payouts", body=body, idempotency_key=idempotency_key)
        return _parse_payout(data)

    def get(self, payout_id: str) -> Payout:
        data = self._http.request("GET", f"/payouts/{payout_id}")
        return _parse_payout(data)
