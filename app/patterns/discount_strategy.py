"""
STRATEGY PATTERN (Behavioral) — Billing Discount Rules.

Problem solved:
    Avoids a growing chain of `if/elif` discount calculations inside
    BillingService. New discount rules can be added as small classes
    without editing existing billing logic (Open/Closed Principle).
"""

from abc import ABC, abstractmethod


class DiscountStrategy(ABC):
    """Common interface for all billing discount rules."""

    @abstractmethod
    def apply(self, amount: float) -> float:
        """Return the final bill amount after applying the discount."""


class NoDiscount(DiscountStrategy):
    """Regular patient: 0% discount."""

    def apply(self, amount: float) -> float:
        return round(amount, 2)


class StudentDiscount(DiscountStrategy):
    """Student patient: 15% discount."""

    def apply(self, amount: float) -> float:
        return round(amount * 0.85, 2)


class SeniorDiscount(DiscountStrategy):
    """Senior citizen patient: 20% discount."""

    def apply(self, amount: float) -> float:
        return round(amount * 0.80, 2)


STRATEGIES = {
    "none": NoDiscount,
    "student": StudentDiscount,
    "senior": SeniorDiscount,
}


def get_discount_strategy(discount_type: str) -> DiscountStrategy:
    """Return the matching DiscountStrategy object for a discount name."""
    key = (discount_type or "none").strip().lower()
    strategy_cls = STRATEGIES.get(key)
    if not strategy_cls:
        raise ValueError(f"Unknown discount type: {discount_type}")
    return strategy_cls()
