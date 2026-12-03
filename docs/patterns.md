# Design Patterns — Clinic System

We intentionally apply **3 classic Gang of Four (GoF) design patterns** inside the Billing module (covering Creational, Structural, and Behavioral categories).

---

## 1. Factory Pattern (Creational) — Payment Method Creation
- **Problem it solves:** Removes scattered `if method == "cash" ... elif method == "card" ...` object-construction logic from `BillingService` so adding a new method (like bKash/Nagad) only touches one factory class.
- **Where it is in the code:** `app/patterns/payment_factory.py` (`PaymentMethodFactory.create`, `PaymentMethod`, `CashPayment`, `CardPayment`) used by `BillingService.pay_bill` in `app/services/billing_service.py`.
- **Rejected alternative & why:** Direct `if/elif` instantiation inside `BillingService` was rejected because it tightly couples billing workflow code to every concrete payment class and its constructor dependencies.

## 2. Adapter Pattern (Structural) — External Payment Gateway Wrapper
- **Problem it solves:** Converts our app's clean `charge(amount_taka, bill_id)` interface into the incompatible third-party SDK call `make_charge(cents, reference)` without leaking external data formats into business logic.
- **Where it is in the code:** `app/patterns/payment_adapter.py` (`PaymentGateway`, `FakeExternalGateway`, `FakePaymentGatewayAdapter`), injected into `BillingService` and `CardPayment`.
- **Rejected alternative & why:** Calling `FakeExternalGateway.make_charge()` directly inside `CardPayment` was rejected because swapping to a real gateway (Stripe/SSLCommerz) later would force changes inside core billing code and complicate unit mocking.

## 3. Strategy Pattern (Behavioral) — Billing Discount Rules
- **Problem it solves:** Encapsulates interchangeable discount formulas (`none` 0%, `student` 15%, `senior` 20%) into separate small classes so discount rules can change or expand without editing `BillingService`.
- **Where it is in the code:** `app/patterns/discount_strategy.py` (`DiscountStrategy`, `NoDiscount`, `StudentDiscount`, `SeniorDiscount`, `get_discount_strategy`), called by `BillingService.create_bill`.
- **Rejected alternative & why:** Subclassing `BillingService` (e.g., `StudentBillingService`, `SeniorBillingService`) was rejected because inheritance creates class explosion whenever discount rules and payment methods are combined.

---

## UML Class Diagram (Mermaid)

```mermaid
classDiagram
    class BillingService {
        -db
        -payment_gateway: PaymentGateway
        +create_bill(appointment_id, base_amount, discount_type)
        +pay_bill(bill_id, payment_method)
    }

    %% Strategy Pattern (Behavioral)
    class DiscountStrategy {
        <<interface>>
        +apply(amount: float) float
    }
    class NoDiscount {
        +apply(amount: float) float
    }
    class StudentDiscount {
        +apply(amount: float) float
    }
    class SeniorDiscount {
        +apply(amount: float) float
    }

    %% Factory Pattern (Creational)
    class PaymentMethodFactory {
        +create(method_name: str, gateway: PaymentGateway)$ PaymentMethod
    }
    class PaymentMethod {
        <<interface>>
        +pay(amount: float, bill_id: int) dict
    }
    class CashPayment {
        +pay(amount: float, bill_id: int) dict
    }
    class CardPayment {
        -gateway: PaymentGateway
        +pay(amount: float, bill_id: int) dict
    }

    %% Adapter Pattern (Structural)
    class PaymentGateway {
        <<interface>>
        +charge(amount_taka: float, bill_id: int) dict
    }
    class FakePaymentGatewayAdapter {
        -external: FakeExternalGateway
        +charge(amount_taka: float, bill_id: int) dict
    }
    class FakeExternalGateway {
        +make_charge(cents: int, reference: str) dict
    }

    BillingService --> DiscountStrategy : uses (Strategy)
    DiscountStrategy <|.. NoDiscount
    DiscountStrategy <|.. StudentDiscount
    DiscountStrategy <|.. SeniorDiscount

    BillingService --> PaymentMethodFactory : creates via (Factory)
    PaymentMethodFactory ..> PaymentMethod : instantiates
    PaymentMethod <|.. CashPayment
    PaymentMethod <|.. CardPayment

    CardPayment --> PaymentGateway : delegates to
    PaymentGateway <|.. FakePaymentGatewayAdapter : implements (Adapter)
    FakePaymentGatewayAdapter --> FakeExternalGateway : wraps
```
