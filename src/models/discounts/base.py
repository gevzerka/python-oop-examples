from abc import ABC, abstractmethod
from decimal import Decimal


class Discount(ABC):
    @abstractmethod
    def apply(self, total: Decimal) -> Decimal:
        """Return the amount payable after applying the discount."""


def validate_discount_value(value: int | float | Decimal) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError("Размер скидки должен быть числом")

    amount = Decimal(str(value))
    if not amount.is_finite() or amount < 0:
        raise ValueError("Размер скидки должен быть конечным и неотрицательным")
    return amount
