from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True, slots=True)
class Payout:
    id: str
    status: str
    amount: int
    currency: str
    bank_code: str
    bank_account: str
    account_name: str
    memo: str
    created_at: Optional[str]
    updated_at: Optional[str]
