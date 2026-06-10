from __future__ import annotations


class SurePayException(Exception):
    """Raised for any non-2xx response from the SurePay API."""

    def __init__(self, http_status: int, code: str, message: str) -> None:
        super().__init__(f"SurePay API error [HTTP {http_status} / {code}]: {message}")
        self._http_status = http_status
        self._code = code
        self._message = message

    @property
    def http_status(self) -> int:
        return self._http_status

    @property
    def code(self) -> str:
        return self._code

    @property
    def message(self) -> str:
        return self._message

    def is_not_found(self) -> bool:
        return self._code == "not_found"

    def is_rate_limit(self) -> bool:
        return self._code == "rate_limit_exceeded"

    def is_insufficient_balance(self) -> bool:
        return self._code == "insufficient_balance"

    def is_duplicate(self) -> bool:
        return self._code == "duplicate_request"
