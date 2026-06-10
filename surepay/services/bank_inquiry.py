from __future__ import annotations

from surepay._internal.http import HttpClient
from surepay.models.bank_inquiry import BankInquiryResult


class BankInquiryService:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def verify(self, bank_code: str, bank_account: str) -> BankInquiryResult:
        data = self._http.request(
            "POST",
            "/bank-inquiry",
            body={"bank_code": bank_code, "bank_account": bank_account},
        )
        return BankInquiryResult(
            bank_code=data.get("bank_code", ""),
            bank_account=data.get("bank_account", ""),
            account_name=data.get("account_name", ""),
        )
