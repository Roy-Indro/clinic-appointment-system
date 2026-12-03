"""
Unit tests for Module 5 (BillingService) and all 3 Design Patterns:
- Strategy (None / Student / Senior discounts)
- Factory  (Cash / Card payment method creation)
- Adapter  (Wrapping FakeExternalGateway)

Uses `unittest.mock.MagicMock` for BOTH the database and payment gateway.
"""

from unittest.mock import MagicMock
import pytest

from app.patterns.discount_strategy import get_discount_strategy
from app.patterns.payment_adapter import FakeExternalGateway, FakePaymentGatewayAdapter
from app.patterns.payment_factory import CardPayment, CashPayment, PaymentMethodFactory
from app.services.billing_service import BillingService


# ------------------------------------------------------------------
# Strategy Pattern Tests
# ------------------------------------------------------------------
@pytest.mark.parametrize(
    "discount_type,expected",
    [
        ("none", 1000.0),
        ("student", 850.0),
        ("senior", 800.0),
    ],
)
def test_discount_strategies(discount_type, expected):
    strategy = get_discount_strategy(discount_type)
    assert strategy.apply(1000.0) == expected


def test_unknown_discount_strategy_raises():
    with pytest.raises(ValueError, match="Unknown discount type"):
        get_discount_strategy("vip")


# ------------------------------------------------------------------
# Adapter Pattern Tests
# ------------------------------------------------------------------
def test_payment_gateway_adapter_translates_taka_to_cents():
    mock_external = MagicMock(spec=FakeExternalGateway)
    mock_external.make_charge.return_value = {"ok": True, "ref_code": "EXT-BILL7-85000"}

    adapter = FakePaymentGatewayAdapter(external_gateway=mock_external)
    result = adapter.charge(amount_taka=850.0, bill_id=7)

    assert result["success"] is True
    assert result["transaction_id"] == "EXT-BILL7-85000"
    mock_external.make_charge.assert_called_once_with(cents=85000, reference="BILL7")


def test_payment_gateway_adapter_handles_declined_payment():
    adapter = FakePaymentGatewayAdapter()
    result = adapter.charge(amount_taka=-10.0, bill_id=1)

    assert result["success"] is False
    assert result["transaction_id"] is None


# ------------------------------------------------------------------
# Factory Pattern Tests
# ------------------------------------------------------------------
def test_payment_method_factory_creates_cash_and_card():
    assert isinstance(PaymentMethodFactory.create("cash"), CashPayment)
    assert isinstance(PaymentMethodFactory.create("card"), CardPayment)

    with pytest.raises(ValueError, match="Unsupported payment method"):
        PaymentMethodFactory.create("bitcoin")


# ------------------------------------------------------------------
# BillingService Tests (Mocked DB + Mocked Payment Gateway)
# ------------------------------------------------------------------
def test_create_bill_applies_student_discount_strategy():
    mock_db = MagicMock()
    mock_db.get_appointment_by_id.return_value = {"id": 3, "patient_id": 1}
    mock_db.add_bill.return_value = 9
    service = BillingService(db=mock_db, payment_gateway=MagicMock())

    bill = service.create_bill(
        appointment_id=3, base_amount=1000.0, discount_type="student"
    )

    assert bill["id"] == 9
    assert bill["final_amount"] == 850.0
    mock_db.add_bill.assert_called_once_with(
        appointment_id=3,
        patient_id=1,
        base_amount=1000.0,
        discount_type="student",
        final_amount=850.0,
    )


def test_pay_bill_with_card_uses_mocked_gateway():
    mock_db = MagicMock()
    mock_db.get_bill_by_id.return_value = {
        "id": 9,
        "final_amount": 850.0,
        "status": "unpaid",
    }
    mock_gateway = MagicMock()
    mock_gateway.charge.return_value = {
        "success": True,
        "transaction_id": "MOCK-TX-99",
        "message": "Approved",
    }
    service = BillingService(db=mock_db, payment_gateway=mock_gateway)

    result = service.pay_bill(bill_id=9, payment_method="card")

    assert result["status"] == "paid"
    assert result["transaction_id"] == "MOCK-TX-99"
    mock_gateway.charge.assert_called_once_with(amount_taka=850.0, bill_id=9)
    mock_db.mark_bill_paid.assert_called_once_with(
        bill_id=9, payment_method="card", transaction_id="MOCK-TX-99"
    )


def test_pay_bill_with_cash_does_not_call_external_gateway():
    mock_db = MagicMock()
    mock_db.get_bill_by_id.return_value = {
        "id": 10,
        "final_amount": 500.0,
        "status": "unpaid",
    }
    mock_gateway = MagicMock()
    service = BillingService(db=mock_db, payment_gateway=mock_gateway)

    result = service.pay_bill(bill_id=10, payment_method="cash")

    assert result["status"] == "paid"
    assert result["transaction_id"] == "CASH-BILL10"
    mock_gateway.charge.assert_not_called()


def test_pay_bill_rejects_already_paid_or_failed_gateway():
    mock_db = MagicMock()
    mock_db.get_bill_by_id.return_value = {
        "id": 11,
        "final_amount": 500.0,
        "status": "paid",
    }
    service = BillingService(db=mock_db, payment_gateway=MagicMock())

    with pytest.raises(ValueError, match="already paid"):
        service.pay_bill(bill_id=11, payment_method="cash")

    # Now test gateway decline
    mock_db.get_bill_by_id.return_value = {
        "id": 12,
        "final_amount": 500.0,
        "status": "unpaid",
    }
    failing_gateway = MagicMock()
    failing_gateway.charge.return_value = {
        "success": False,
        "transaction_id": None,
        "message": "Card declined",
    }
    service = BillingService(db=mock_db, payment_gateway=failing_gateway)
    with pytest.raises(RuntimeError, match="Card declined"):
        service.pay_bill(bill_id=12, payment_method="card")
