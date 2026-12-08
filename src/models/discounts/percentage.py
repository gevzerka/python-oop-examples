from decimal import Decimal, ROUND_HALF_UP

from src.models.discounts.base import Discount, validate_discount_value


class PercentageDiscount(Discount):
    def __init__(self, percent: int | float | Decimal) -> None:
        self._percent = validate_discount_value(percent)
        if self._percent > 100:
            raise ValueError("Процент скидки не может быть больше 100")

    def apply(self, total: Decimal) -> Decimal:
        if self._percent == 0:
            return total

        payable = total * (1 - self._percent / 100)
        return payable.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
