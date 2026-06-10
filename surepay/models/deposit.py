from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True, slots=True)
class Deposit:
    id: str
    request_id: Optional[str]
    status: str
    amount: int
    currency: str
    checkout_url: Optional[str]
    qr_code: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]
