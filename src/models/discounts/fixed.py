from decimal import Decimal

from src.models.discounts.base import Discount, validate_discount_value


class FixedDiscount(Discount):
    def __init__(self, amount: int | float | Decimal) -> None:
        self._amount = validate_discount_value(amount)

    def apply(self, total: Decimal) -> Decimal:
        return max(Decimal('0'), total - self._amount)
