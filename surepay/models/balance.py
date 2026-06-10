from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Balance:
    balance: int
    hold: int
    available: int
    currency: str
