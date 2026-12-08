from decimal import Decimal

import pytest

from src.models.customer import Customer
from src.models.discounts.fixed import FixedDiscount
from src.models.discounts.percentage import PercentageDiscount
from src.models.order import Order
from src.models.product import Product


@pytest.mark.parametrize(
    ('discount', 'expected'),
    [
        pytest.param(None, Decimal('500'), id='no-discount'),
        pytest.param(PercentageDiscount(10), Decimal('450'), id='percentage'),
        pytest.param(FixedDiscount(100), Decimal('400'), id='fixed'),
        pytest.param(FixedDiscount(600), Decimal('0'), id='fixed-above-total'),
        pytest.param(PercentageDiscount(100), Decimal('0'), id='full-percentage'),
        pytest.param(PercentageDiscount(0), Decimal('500'), id='zero-percentage'),
    ],
)
def test_order_calculates_payable_total(discount, expected):
    customer = Customer('Dima', 'dimaexample@gmail.com')
    product = Product('Soup', 250, 5)
    order = Order(customer, discount=discount)
    order.add_item(product, 2)

    assert order.get_total_price() == Decimal('500')
    assert order.get_payable_total() == expected

    order.place_order()

    assert order.get_payable_total() == expected
    assert product.stock == 3


def test_percentage_discount_rounds_half_kopeck_up():
    discount = PercentageDiscount(50)

    assert discount.apply(Decimal('10.01')) == Decimal('5.01')


@pytest.mark.parametrize('discount_type', [FixedDiscount, PercentageDiscount])
@pytest.mark.parametrize('value', [-1, True, '10', Decimal('NaN'), float('inf')])
def test_discount_rejects_invalid_values(discount_type, value):
    with pytest.raises(ValueError):
        discount_type(value)


def test_percentage_discount_rejects_percent_above_100():
    with pytest.raises(ValueError):
        PercentageDiscount(101)
