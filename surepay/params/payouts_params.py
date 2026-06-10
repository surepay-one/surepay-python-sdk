from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlencode


@dataclass
class PayoutsListParams:
    page: Optional[int] = None
    page_size: Optional[int] = None
    status: Optional[str] = None

    def to_query_string(self) -> str:
        pairs: dict = {}
        if self.page is not None:
            pairs["page"] = self.page
        if self.page_size is not None:
            pairs["page_size"] = self.page_size
        if self.status:
            pairs["status"] = self.status
        return ("?" + urlencode(pairs)) if pairs else ""
