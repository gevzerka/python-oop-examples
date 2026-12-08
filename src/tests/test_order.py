from decimal import Decimal

import pytest

from src.exceptions import EmptyOrderError, OrderAlreadyPlacedError, OutOfStockError
from src.models.product import Product
from src.models.customer import Customer
from src.models.order import Order

class TestOrder:
    def test_create_order_object(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')

        with pytest.raises(TypeError):
            order = Order('a')

        order = Order(customer)

        assert not order.items
        assert order.customer == customer

    def test_add_item(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        order = Order(customer)

        with pytest.raises(TypeError):
            order.add_item(customer, 5)

        with pytest.raises(ValueError):
            order.add_item(water, -5)

        order.add_item(water, 5)

        assert order.items[0].product == water
        assert order.items[0].quantity == 5

    def test_get_total_price(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        pizza = Product('Pepperoni', 120, 4)
        order = Order(customer)
        order.add_item(water, 2)
        order.add_item(pizza, 2)
        res = order.get_total_price()
        assert res == 350

    def test_items_count(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        pizza = Product('Pepperoni', 120, 4)
        order = Order(customer)
        order.add_item(water, 2)
        order.add_item(pizza, 4)
        res = order.get_items_count()
        assert res == 6

    def test_positive_place_order(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        pizza = Product('Pepperoni', 120, 4)
        order = Order(customer)
        order.add_item(water, 2)
        order.add_item(pizza, 4)
        order.place_order()
        assert order.is_placed
        assert water.stock == 8
        assert pizza.stock == 0

    def test_place_order_restores_stock_when_later_product_is_unavailable(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        pizza = Product('Pepperoni', 120, 4)
        order = Order(customer)
        order.add_item(water, 2)
        order.add_item(pizza, 6)
        with pytest.raises(OutOfStockError):
            order.place_order()

        assert not order.is_placed
        assert water.stock == 10
        assert pizza.stock == 4

    def test_positive_place_order_two_positions(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        order = Order(customer)
        order.add_item(water, 2)
        order.add_item(water, 5)
        order.place_order()
        assert order.is_placed
        assert water.stock == 3

    def test_negative_place_order_two_positions(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        order = Order(customer)
        order.add_item(water, 7)
        order.add_item(water, 5)
        with pytest.raises(OutOfStockError) as error:
            order.place_order()

        assert error.value.requested == 12
        assert not order.is_placed
        assert water.stock == 10

    def test_place_order_again(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        order = Order(customer)
        order.add_item(water, 2)
        order.add_item(water, 5)
        order.place_order()
        with pytest.raises(OrderAlreadyPlacedError):
            order.place_order()

        assert order.is_placed
        assert water.stock == 3

    def test_cannot_add_item_after_order_is_placed(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 10)
        order = Order(customer)
        order.add_item(water, 2)
        order.place_order()
        with pytest.raises(OrderAlreadyPlacedError):
            order.add_item(water, 5)

        assert order.is_placed is True
        assert order.get_items_count() == 2
        assert water.stock == 8

    def test_can_retry_order_after_restock(self):
        customer = Customer('Dima', 'dimaexample@gmail.com')
        water = Product('Coca-Cola', 55, 5)
        order = Order(customer)
        order.add_item(water, 7)
        with pytest.raises(OutOfStockError):
            order.place_order()

        assert order.is_placed is False
        assert water.stock == 5

        water.restock(2)
        order.place_order()

        assert order.is_placed
        assert water.stock == 0

    def test_cannot_place_empty_order(self):
        order = Order(Customer('Dima', 'dimaexample@gmail.com'))

        with pytest.raises(EmptyOrderError):
            order.place_order()

        assert not order.is_placed

    def test_each_item_keeps_price_at_time_of_adding(self):
        order = Order(Customer('Dima', 'dimaexample@gmail.com'))
        product = Product('Soup', 100, 10)
        order.add_item(product, 2)

        product.price = 120
        order.add_item(product, 1)

        first_item, second_item = order.items
        assert first_item.unit_price == Decimal('100')
        assert second_item.unit_price == Decimal('120')
        assert order.get_total_price() == Decimal('320')

        order.place_order()
        product.price = 150

        assert order.get_total_price() == Decimal('320')
