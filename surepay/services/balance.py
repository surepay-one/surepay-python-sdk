from __future__ import annotations

from surepay._internal.http import HttpClient
from surepay.models.balance import Balance


def _parse(data: dict) -> Balance:
    return Balance(
        balance=int(data["balance"]),
        hold=int(data["hold"]),
        available=int(data["available"]),
        currency=str(data["currency"]),
    )


class BalanceService:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def get(self) -> Balance:
        data = self._http.request("GET", "/balance")
        return _parse(data)
