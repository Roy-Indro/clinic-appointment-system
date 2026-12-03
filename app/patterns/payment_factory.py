"""
FACTORY PATTERN (Creational) — Payment Method Creator.

Problem solved:
    Centralizes the creation of Cash and Card payment objects in one place,
    so BillingService does not need to know how each payment class is built
    or whether it requires a payment gateway adapter.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from app.patterns.payment_adapter import FakePaymentGatewayAdapter, PaymentGateway


class PaymentMethod(ABC):
    """Common interface for all payment methods."""

    @abstractmethod
    def pay(self, amount: float, bill_id: int) -> Dict[str, Any]:
        """Process a payment and return a result dict."""


class CashPayment(PaymentMethod):
    """Handles in-person cash payment at the clinic counter."""

    def pay(self, amount: float, bill_id: int) -> Dict[str, Any]:
        if amount <= 0:
            return {
                "success": False,
                "transaction_id": None,
                "message": "Cash amount must be positive",
            }
        return {
            "success": True,
            "transaction_id": f"CASH-BILL{bill_id}",
            "message": "Cash payment received at desk",
        }


class CardPayment(PaymentMethod):
    """Handles card payment by delegating to a PaymentGateway adapter."""

    def __init__(self, gateway: PaymentGateway) -> None:
        self._gateway = gateway

    def pay(self, amount: float, bill_id: int) -> Dict[str, Any]:
        return self._gateway.charge(amount_taka=amount, bill_id=bill_id)


class PaymentMethodFactory:
    """Creates the right PaymentMethod instance based on method name."""

    @staticmethod
    def create(
        method_name: str, gateway: Optional[PaymentGateway] = None
    ) -> PaymentMethod:
        key = (method_name or "").strip().lower()
        if key == "cash":
            return CashPayment()
        if key == "card":
            return CardPayment(gateway or FakePaymentGatewayAdapter())
        raise ValueError(f"Unsupported payment method: {method_name}")
