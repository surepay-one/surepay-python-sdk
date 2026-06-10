from __future__ import annotations

from typing import Optional

from surepay._internal.http import HttpClient
from surepay.services.balance import BalanceService
from surepay.services.bank_inquiry import BankInquiryService
from surepay.services.deposits import DepositsService
from surepay.services.payouts import PayoutsService
from surepay.services.webhooks import WebhookVerifier

DEFAULT_BASE_URL = "https://api.surepay.one/merchant/v1"
DEFAULT_TIMEOUT = 30.0
DEFAULT_MAX_RETRIES = 3


class SurePay:
    """Entry point for the SurePay Python SDK.

    Usage::

        import os
        from surepay import SurePay

        client = SurePay.builder(
            os.environ["SUREPAY_API_KEY"],
            os.environ["SUREPAY_API_SECRET"],
        ).build()

        bal = client.balance.get()
    """

    def __init__(
        self,
        api_key: str,
        api_secret: Optional[str] = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        max_retries: int = DEFAULT_MAX_RETRIES,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        http = HttpClient(
            api_key=api_key,
            api_secret=api_secret or "",
            base_url=base_url,
            max_retries=max_retries,
            timeout=timeout,
        )
        self.balance: BalanceService = BalanceService(http)
        self.deposits: DepositsService = DepositsService(http)
        self.payouts: PayoutsService = PayoutsService(http)
        self.bank_inquiry: BankInquiryService = BankInquiryService(http)
        self.webhooks: WebhookVerifier = WebhookVerifier(api_secret or "")

    @staticmethod
    def builder(api_key: str, api_secret: Optional[str] = None) -> "Builder":
        return Builder(api_key, api_secret)


class Builder:
    def __init__(self, api_key: str, api_secret: Optional[str]) -> None:
        self._api_key = api_key
        self._api_secret = api_secret or ""
        self._base_url = DEFAULT_BASE_URL
        self._max_retries = DEFAULT_MAX_RETRIES
        self._timeout = DEFAULT_TIMEOUT

    def base_url(self, v: str) -> "Builder":
        self._base_url = v
        return self

    def max_retries(self, v: int) -> "Builder":
        self._max_retries = v
        return self

    def timeout(self, v: float) -> "Builder":
        self._timeout = v
        return self

    def build(self) -> SurePay:
        return SurePay(
            api_key=self._api_key,
            api_secret=self._api_secret,
            base_url=self._base_url,
            max_retries=self._max_retries,
            timeout=self._timeout,
        )
