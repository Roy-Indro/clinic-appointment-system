"""
Module 5 Service: Billing (Create Bill with Discount Strategy, Pay via Factory + Adapter).
"""

from typing import Any, Dict, List, Optional

from app.patterns.discount_strategy import get_discount_strategy
from app.patterns.payment_adapter import FakePaymentGatewayAdapter, PaymentGateway
from app.patterns.payment_factory import PaymentMethodFactory


class BillingService:
    """Coordinates bill creation and payment processing using our 3 patterns."""

    def __init__(
        self, db: Any, payment_gateway: Optional[PaymentGateway] = None
    ) -> None:
        self.db = db
        self.payment_gateway = payment_gateway or FakePaymentGatewayAdapter()

    def list_bills(self) -> List[Dict[str, Any]]:
        return self.db.get_all_bills()

    def create_bill(
        self,
        appointment_id: int,
        base_amount: float,
        discount_type: str = "none",
    ) -> Dict[str, Any]:
        if base_amount is None or float(base_amount) <= 0:
            raise ValueError("Base amount must be greater than zero.")

        appointment = self.db.get_appointment_by_id(appointment_id)
        if not appointment:
            raise LookupError(f"Appointment {appointment_id} not found.")

        # Strategy Pattern: apply none / student / senior discount
        strategy = get_discount_strategy(discount_type)
        final_amount = strategy.apply(float(base_amount))

        bill_id = self.db.add_bill(
            appointment_id=appointment_id,
            patient_id=appointment["patient_id"],
            base_amount=float(base_amount),
            discount_type=discount_type.strip().lower(),
            final_amount=final_amount,
        )
        return {
            "id": bill_id,
            "appointment_id": appointment_id,
            "patient_id": appointment["patient_id"],
            "base_amount": float(base_amount),
            "discount_type": discount_type.strip().lower(),
            "final_amount": final_amount,
            "status": "unpaid",
        }

    def pay_bill(self, bill_id: int, payment_method: str) -> Dict[str, Any]:
        bill = self.db.get_bill_by_id(bill_id)
        if not bill:
            raise LookupError(f"Bill {bill_id} not found.")
        if bill["status"] == "paid":
            raise ValueError(f"Bill {bill_id} is already paid.")

        # Factory Pattern (+ Adapter Pattern when payment_method == "card")
        method = PaymentMethodFactory.create(
            method_name=payment_method, gateway=self.payment_gateway
        )
        result = method.pay(amount=float(bill["final_amount"]), bill_id=bill_id)

        if not result.get("success"):
            raise RuntimeError(result.get("message", "Payment failed."))

        self.db.mark_bill_paid(
            bill_id=bill_id,
            payment_method=payment_method.strip().lower(),
            transaction_id=result["transaction_id"],
        )
        return {
            "id": bill_id,
            "status": "paid",
            "payment_method": payment_method.strip().lower(),
            "transaction_id": result["transaction_id"],
            "message": result["message"],
        }
