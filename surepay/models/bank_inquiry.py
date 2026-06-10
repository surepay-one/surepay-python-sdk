from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BankInquiryResult:
    bank_code: str
    bank_account: str
    account_name: str
