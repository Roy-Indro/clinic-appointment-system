"""
ADAPTER PATTERN (Structural) — External Payment Gateway Wrapper.

Problem solved:
    Our billing code expects a clean `charge(amount_taka, bill_id)` call,
    while the external gateway (`FakeExternalGateway`) uses a different
    interface (`make_charge(cents, reference)`). The adapter translates
    between the two so our app is decoupled from third-party SDK details.

Note:
    `FakeExternalGateway` runs 100% locally with no internet required.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict


class FakeExternalGateway:
    """
    Simulates a third-party payment SDK with an incompatible interface.
    Accepts integer `cents` and a string `reference`, returns `ok` + `ref_code`.
    """

    def make_charge(self, cents: int, reference: str) -> Dict[str, Any]:
        if cents <= 0:
            return {"ok": False, "error": "Amount must be positive"}
        # Local deterministic transaction reference (no internet needed)
        return {
            "ok": True,
            "ref_code": f"EXT-{reference}-{cents}",
        }


class PaymentGateway(ABC):
    """Target interface our clinic application expects."""

    @abstractmethod
    def charge(self, amount_taka: float, bill_id: int) -> Dict[str, Any]:
        """Charge `amount_taka` for `bill_id` and return a standard dict."""


class FakePaymentGatewayAdapter(PaymentGateway):
    """Adapts `FakeExternalGateway` to our `PaymentGateway` interface."""

    def __init__(self, external_gateway: FakeExternalGateway | None = None) -> None:
        self._external = external_gateway or FakeExternalGateway()

    def charge(self, amount_taka: float, bill_id: int) -> Dict[str, Any]:
        # Translate Taka (float) -> cents (int) and bill_id -> string reference
        cents = int(round(amount_taka * 100))
        reference = f"BILL{bill_id}"
        raw_response = self._external.make_charge(cents=cents, reference=reference)

        if raw_response.get("ok"):
            return {
                "success": True,
                "transaction_id": raw_response["ref_code"],
                "message": "Card payment approved by local gateway",
            }
        return {
            "success": False,
            "transaction_id": None,
            "message": raw_response.get("error", "Payment declined"),
        }
