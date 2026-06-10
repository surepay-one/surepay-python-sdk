from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlencode


@dataclass
class DepositsListParams:
    page: Optional[int] = None
    page_size: Optional[int] = None
    status: Optional[str] = None
    from_date: Optional[str] = None
    to_date: Optional[str] = None

    def to_query_string(self) -> str:
        pairs: dict = {}
        if self.page is not None:
            pairs["page"] = self.page
        if self.page_size is not None:
            pairs["page_size"] = self.page_size
        if self.status:
            pairs["status"] = self.status
        if self.from_date:
            pairs["from_date"] = self.from_date
        if self.to_date:
            pairs["to_date"] = self.to_date
        return ("?" + urlencode(pairs)) if pairs else ""
