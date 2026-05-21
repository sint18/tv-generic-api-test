from __future__ import annotations

import unittest

from fastapi import HTTPException

from app.main import (
    DISABLED_BROKER_TOKEN,
    VALID_BROKER_TOKEN,
    app,
    authorize_broker_request,
    get_broker_vehicle,
)
from app.mock_data import build_forbidden_response, build_not_found_response, build_unauthenticated_response


class BrokerVehicleApiTests(unittest.TestCase):
    def test_routes_match_broker_vehicle_surface(self) -> None:
        self.assertEqual(
            [route.path for route in app.routes],
            [
                "/openapi.json",
                "/docs",
                "/docs/oauth2-redirect",
                "/redoc",
                "/openapi.yaml",
                "/api/agent/broker/vehicles/{id}",
            ],
        )

    def test_authorization_accepts_expected_bearer_token(self) -> None:
        class Creds:
            scheme = "Bearer"
            credentials = VALID_BROKER_TOKEN

        self.assertIsNone(authorize_broker_request(Creds()))

    def test_authorization_rejects_missing_or_invalid_token(self) -> None:
        with self.assertRaises(HTTPException) as missing_context:
            authorize_broker_request(None)

        class BadCreds:
            scheme = "Bearer"
            credentials = "bad-token"

        with self.assertRaises(HTTPException) as invalid_context:
            authorize_broker_request(BadCreds())

        self.assertEqual(missing_context.exception.status_code, 401)
        self.assertEqual(missing_context.exception.detail, build_unauthenticated_response()["message"])
        self.assertEqual(invalid_context.exception.status_code, 401)

    def test_authorization_rejects_disabled_broker_token(self) -> None:
        class DisabledCreds:
            scheme = "Bearer"
            credentials = DISABLED_BROKER_TOKEN

        with self.assertRaises(HTTPException) as context:
            authorize_broker_request(DisabledCreds())

        self.assertEqual(context.exception.status_code, 403)
        self.assertEqual(context.exception.detail, build_forbidden_response()["message"])

    def test_vehicle_123_returns_retrieved_details_and_colors(self) -> None:
        response = get_broker_vehicle(123, "salary-sacrifice-band-one", True)

        self.assertTrue(response["success"])
        vehicle = response["data"]["vehicle"]
        self.assertEqual(vehicle["vehicle_specification_id"], 123)
        self.assertEqual(vehicle["details"]["status"], "retrieved")
        self.assertEqual(vehicle["colors"]["status"], "retrieved")
        self.assertEqual(vehicle["colors"]["colors"], ["Red", "Blue"])

    def test_vehicle_124_returns_pending_variant(self) -> None:
        response = get_broker_vehicle(124, "salary-sacrifice-band-one", True)

        vehicle = response["data"]["vehicle"]
        self.assertEqual(vehicle["details"]["status"], "pending")
        self.assertEqual(vehicle["colors"]["status"], "pending")
        self.assertEqual(vehicle["colors"]["colors"], {})

    def test_vehicle_125_returns_failed_details_variant(self) -> None:
        response = get_broker_vehicle(125, "salary-sacrifice-band-one", True)

        vehicle = response["data"]["vehicle"]
        self.assertEqual(vehicle["details"]["status"], "failed")
        self.assertEqual(vehicle["colors"]["status"], "retrieved")

    def test_maintenance_flag_changes_returned_maintenance_values(self) -> None:
        with_maintenance = get_broker_vehicle(123, "salary-sacrifice-band-one", True)
        without_maintenance = get_broker_vehicle(123, "salary-sacrifice-band-one", False)

        with_price = with_maintenance["data"]["vehicle"]["prices"][0]
        without_price = without_maintenance["data"]["vehicle"]["prices"][0]

        self.assertGreater(with_price["maintenance_monthly_price"], 0)
        self.assertEqual(without_price["maintenance_monthly_price"], 0)
        self.assertEqual(without_price["salary_sacrifice_calculations"]["monthly"]["maintenance"], 0)

    def test_tax_band_reference_changes_salary_sacrifice_percentages(self) -> None:
        band_one = get_broker_vehicle(123, "salary-sacrifice-band-one", True)
        band_two = get_broker_vehicle(123, "salary-sacrifice-band-two", True)

        one = band_one["data"]["vehicle"]["prices"][0]["salary_sacrifice_calculations"]
        two = band_two["data"]["vehicle"]["prices"][0]["salary_sacrifice_calculations"]

        self.assertEqual(one["tax_saving_percentage"], 20)
        self.assertEqual(two["tax_saving_percentage"], 40)
        self.assertNotEqual(one["annual_saving_amount"], two["annual_saving_amount"])

    def test_unknown_vehicle_returns_404_shape(self) -> None:
        with self.assertRaises(HTTPException) as context:
            get_broker_vehicle(999, "salary-sacrifice-band-one", True)

        self.assertEqual(context.exception.status_code, 404)
        self.assertEqual(context.exception.detail, build_not_found_response()["message"])


if __name__ == "__main__":
    unittest.main()
