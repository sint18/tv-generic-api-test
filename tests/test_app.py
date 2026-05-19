from __future__ import annotations

import unittest

from app.main import app, list_cars, list_customers, list_orders


class MockCustomerDatabaseApiTests(unittest.TestCase):
    def test_only_plain_mock_routes_are_registered(self) -> None:
        self.assertEqual([route.path for route in app.routes], ["/cars", "/customers", "/orders"])

    def test_cars_returns_all_items_without_filters(self) -> None:
        response = list_cars()

        self.assertEqual(response.count, 4)
        self.assertEqual(len(response.items), 4)

    def test_cars_filters_by_car_id(self) -> None:
        response = list_cars(carId="CAR-1002")

        self.assertEqual(response.count, 1)
        self.assertEqual(response.items[0].carId, "CAR-1002")

    def test_cars_filters_by_make_and_status(self) -> None:
        response = list_cars(make="Tesla", status="available")

        self.assertEqual(response.count, 1)
        self.assertEqual(response.items[0].make, "Tesla")
        self.assertEqual(response.items[0].status, "available")

    def test_customers_returns_all_items_without_filters(self) -> None:
        response = list_customers()

        self.assertEqual(response.count, 3)
        self.assertEqual(len(response.items), 3)

    def test_customers_filters_by_customer_id(self) -> None:
        response = list_customers(customerId="CUST-1002")

        self.assertEqual(response.count, 1)
        self.assertEqual(response.items[0].customerId, "CUST-1002")
        self.assertEqual(response.items[0].orderCount, 1)

    def test_customers_supports_email_and_phone_lookup(self) -> None:
        by_email = list_customers(email="alex.morgan@example.com")
        by_phone = list_customers(phone="+447700900223")

        self.assertEqual(by_email.count, 1)
        self.assertEqual(by_email.items[0].customerId, "CUST-1003")
        self.assertEqual(by_phone.count, 1)
        self.assertEqual(by_phone.items[0].customerId, "CUST-1002")

    def test_orders_returns_all_items_without_filters(self) -> None:
        response = list_orders()

        self.assertEqual(response.count, 4)
        self.assertEqual(len(response.items), 4)

    def test_orders_filters_by_order_id(self) -> None:
        response = list_orders(orderId="ORD-2002")

        self.assertEqual(response.count, 1)
        self.assertEqual(response.items[0].orderId, "ORD-2002")
        self.assertEqual(response.items[0].status, "processing")

    def test_orders_returns_all_orders_for_customer(self) -> None:
        response = list_orders(customerId="CUST-1001")

        self.assertEqual(response.count, 2)
        self.assertTrue(all(item.customerId == "CUST-1001" for item in response.items))

    def test_orders_filters_by_status(self) -> None:
        response = list_orders(status="delivered")

        self.assertEqual(response.count, 1)
        self.assertEqual(response.items[0].orderId, "ORD-2003")

    def test_orders_supports_combined_customer_and_status_filters(self) -> None:
        response = list_orders(customerId="CUST-1001", status="shipped")

        self.assertEqual(response.count, 1)
        self.assertEqual(response.items[0].orderId, "ORD-2001")

    def test_empty_results_return_zero_count(self) -> None:
        cars_response = list_cars(make="Volvo")
        customers_response = list_customers(customerId="CUST-9999")
        orders_response = list_orders(customerId="CUST-9999")

        self.assertEqual(cars_response.items, [])
        self.assertEqual(cars_response.count, 0)
        self.assertEqual(customers_response.items, [])
        self.assertEqual(customers_response.count, 0)
        self.assertEqual(orders_response.items, [])
        self.assertEqual(orders_response.count, 0)


if __name__ == "__main__":
    unittest.main()
