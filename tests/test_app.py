from __future__ import annotations

import unittest

from fastapi import HTTPException

from app.main import (
    DISABLED_BROKER_TOKEN,
    VALID_BROKER_TOKEN,
    app,
    authorize_broker_request,
    create_quote,
    get_broker_vehicle,
    get_broker_vehicle_prices,
    get_quote,
    list_broker_vehicles,
    reserve_vehicle,
)
from app.mock_data import (
    build_conflict_response,
    build_forbidden_response,
    build_not_found_response,
    build_unauthenticated_response,
)
from app.schemas import QuoteCreateRequest, ReservationRequest


class BrokerVehicleApiTests(unittest.TestCase):
    def test_routes_match_phase_two_surface(self) -> None:
        self.assertEqual(
            [route.path for route in app.routes],
            [
                "/openapi.json",
                "/docs",
                "/docs/oauth2-redirect",
                "/redoc",
                "/openapi.yaml",
                "/api/agent/broker/vehicles",
                "/api/agent/broker/vehicles/{id}",
                "/api/agent/broker/vehicles/{id}/prices",
                "/api/agent/broker/quotes",
                "/api/agent/broker/quotes/{id}",
                "/api/agent/broker/vehicles/{id}/reserve",
            ],
        )

    def test_authorization_accepts_expected_bearer_token(self) -> None:
        class Creds:
            scheme = "Bearer"
            credentials = VALID_BROKER_TOKEN

        self.assertIsNone(authorize_broker_request(Creds()))

    def test_authorization_rejects_missing_invalid_and_disabled_tokens(self) -> None:
        with self.assertRaises(HTTPException) as missing_context:
            authorize_broker_request(None)

        class BadCreds:
            scheme = "Bearer"
            credentials = "bad-token"

        with self.assertRaises(HTTPException) as invalid_context:
            authorize_broker_request(BadCreds())

        class DisabledCreds:
            scheme = "Bearer"
            credentials = DISABLED_BROKER_TOKEN

        with self.assertRaises(HTTPException) as disabled_context:
            authorize_broker_request(DisabledCreds())

        self.assertEqual(missing_context.exception.status_code, 401)
        self.assertEqual(missing_context.exception.detail, build_unauthenticated_response()["message"])
        self.assertEqual(invalid_context.exception.status_code, 401)
        self.assertEqual(disabled_context.exception.status_code, 403)
        self.assertEqual(disabled_context.exception.detail, build_forbidden_response()["message"])

    def test_vehicle_search_returns_paginated_results(self) -> None:
        response = list_broker_vehicles(page=1, per_page=2)

        self.assertTrue(response["success"])
        self.assertEqual(len(response["data"]["items"]), 2)
        self.assertEqual(response["data"]["pagination"]["total"], 6)
        self.assertEqual(response["data"]["pagination"]["total_pages"], 3)

    def test_vehicle_search_filters_by_make_featured_and_price_range(self) -> None:
        response = list_broker_vehicles(make="Tesla", is_featured=True, min_price_per_month=500, max_price_per_month=550)

        self.assertEqual(len(response["data"]["items"]), 1)
        self.assertEqual(response["data"]["items"][0]["vehicle_specification_id"], 128)

    def test_get_broker_vehicle_still_returns_full_success_shape(self) -> None:
        response = get_broker_vehicle(123, "salary-sacrifice-band-one", True)

        self.assertTrue(response["success"])
        self.assertEqual(response["data"]["vehicle"]["vehicle_specification_id"], 123)
        self.assertEqual(response["data"]["vehicle"]["details"]["status"], "retrieved")

    def test_get_broker_vehicle_prices_returns_price_only_payload(self) -> None:
        response = get_broker_vehicle_prices(126, "salary-sacrifice-band-two", False)

        self.assertTrue(response["success"])
        self.assertEqual(response["data"]["vehicle_specification_id"], 126)
        self.assertEqual(len(response["data"]["prices"]), 1)
        self.assertEqual(response["data"]["prices"][0]["maintenance_monthly_price"], 0)

    def test_quote_creation_returns_draft_quote_and_pricing_preview(self) -> None:
        payload = QuoteCreateRequest(
            vehicle_specification_id=127,
            term_in_months=48,
            annual_mileage=10000,
            tax_band_reference="salary-sacrifice-band-one",
            maintenance_included=True,
            customer_reference="CUST-ECHO",
        )

        response = create_quote(payload)

        self.assertTrue(response["success"])
        quote = response["data"]["quote"]
        self.assertEqual(quote["status"], "draft")
        self.assertEqual(quote["vehicle_specification_id"], 127)
        self.assertIn("pricing_preview", quote)

    def test_get_quote_returns_existing_quote(self) -> None:
        response = get_quote("Q-1002")

        self.assertTrue(response["success"])
        self.assertEqual(response["data"]["quote"]["status"], "sent")

    def test_reserve_vehicle_returns_conflict_for_reserved_vehicle(self) -> None:
        payload = ReservationRequest(customer_reference="CUST-ZETA", reservation_note="Urgent customer.")

        with self.assertRaises(HTTPException) as context:
            reserve_vehicle(128, payload)

        self.assertEqual(context.exception.status_code, 409)
        self.assertEqual(context.exception.detail, build_conflict_response()["message"])

    def test_reserve_vehicle_creates_reservation_for_available_vehicle(self) -> None:
        payload = ReservationRequest(customer_reference="CUST-ZETA", reservation_note="Urgent customer.")

        response = reserve_vehicle(126, payload)

        self.assertTrue(response["success"])
        self.assertEqual(response["data"]["reservation"]["vehicle_specification_id"], 126)
        self.assertEqual(response["data"]["reservation"]["status"], "confirmed")

    def test_unknown_vehicle_and_quote_return_not_found(self) -> None:
        with self.assertRaises(HTTPException) as vehicle_context:
            get_broker_vehicle(999, "salary-sacrifice-band-one", True)

        with self.assertRaises(HTTPException) as quote_context:
            get_quote("Q-9999")

        self.assertEqual(vehicle_context.exception.status_code, 404)
        self.assertEqual(vehicle_context.exception.detail, build_not_found_response()["message"])
        self.assertEqual(quote_context.exception.status_code, 404)
        self.assertEqual(quote_context.exception.detail, build_not_found_response()["message"])

    def test_invalid_tax_band_is_rejected(self) -> None:
        with self.assertRaises(HTTPException) as context:
            get_broker_vehicle_prices(123, "band-one", True)

        self.assertEqual(context.exception.status_code, 422)


if __name__ == "__main__":
    unittest.main()
