from __future__ import annotations

from copy import deepcopy


VALID_BROKER_TOKEN = "broker-agent-valid-token-2026"
DISABLED_BROKER_TOKEN = "broker-agent-disabled-token-2026"

TAX_BAND_CONFIGS = {
    "salary-sacrifice-band-one": {
        "tax_saving_percentage": 20,
        "employer_ni_saving_percentage": 10,
        "employee_ni_saving_percentage": 12,
        "bik_tax_percentage": 2,
    },
    "salary-sacrifice-band-two": {
        "tax_saving_percentage": 40,
        "employer_ni_saving_percentage": 12,
        "employee_ni_saving_percentage": 2,
        "bik_tax_percentage": 2,
    },
    "salary-sacrifice-band-three": {
        "tax_saving_percentage": 45,
        "employer_ni_saving_percentage": 13,
        "employee_ni_saving_percentage": 2,
        "bik_tax_percentage": 2,
    },
}

BROKER_VEHICLE_TEMPLATES = {
    123: {
        "id": 10,
        "vehicle_specification_id": 123,
        "name": "Tesla Model 3",
        "make": "Tesla",
        "model": "Model 3",
        "fuel_type": "Electric",
        "lowest_price_per_month": 420,
        "lowest_price_per_month_including_vat": 504,
        "p11d_cost": 45000,
        "is_featured": True,
        "image_url": "https://example.com/images/tesla-model-3.jpg",
        "details": {
            "status": "retrieved",
            "body_style": "Saloon",
            "number_of_doors": 4,
            "number_of_seats": 5,
            "zero_to_sixty_two_mph_in_seconds": 5.8,
            "luggage_capacity_seats_up_in_litres": 480,
            "luggage_capacity_seats_down_in_litres": 1200,
            "top_speed_in_mph": 130,
            "range_in_miles": 250,
            "range_in_km": 402,
            "weight_in_kg": 1800,
            "length_in_mm": 4713,
            "width_in_mm": 1827,
        },
        "colors": {
            "status": "retrieved",
            "colors": ["Red", "Blue"],
        },
        "price_templates": [
            {
                "id": 100,
                "term_in_months": 24,
                "annual_mileage": 8000,
                "monthly_price": 420,
                "monthly_price_including_vat": 504,
                "maintenance_monthly_price": 35,
                "maintenance_monthly_price_including_vat": 42,
            }
        ],
    },
    124: {
        "id": 11,
        "vehicle_specification_id": 124,
        "name": "Polestar 2",
        "make": "Polestar",
        "model": "2",
        "fuel_type": "Electric",
        "lowest_price_per_month": 465,
        "lowest_price_per_month_including_vat": 558,
        "p11d_cost": 47200,
        "is_featured": False,
        "image_url": None,
        "details": {
            "status": "pending",
            "message": "Vehicle details are being prepared, please try again shortly.",
        },
        "colors": {
            "status": "pending",
            "colors": {},
        },
        "price_templates": [
            {
                "id": 101,
                "term_in_months": 36,
                "annual_mileage": 10000,
                "monthly_price": 465,
                "monthly_price_including_vat": 558,
                "maintenance_monthly_price": 32,
                "maintenance_monthly_price_including_vat": 38.4,
            }
        ],
    },
    125: {
        "id": 12,
        "vehicle_specification_id": 125,
        "name": "BMW i4",
        "make": "BMW",
        "model": "i4",
        "fuel_type": "Electric",
        "lowest_price_per_month": 510,
        "lowest_price_per_month_including_vat": 612,
        "p11d_cost": 51995,
        "is_featured": False,
        "image_url": None,
        "details": {
            "status": "failed",
            "message": "Vehicle details could not be retrieved. Please contact support if this persists.",
        },
        "colors": {
            "status": "retrieved",
            "colors": ["Black Sapphire", "Brooklyn Grey"],
        },
        "price_templates": [
            {
                "id": 102,
                "term_in_months": 24,
                "annual_mileage": 12000,
                "monthly_price": 510,
                "monthly_price_including_vat": 612,
                "maintenance_monthly_price": 40,
                "maintenance_monthly_price_including_vat": 48,
            }
        ],
    },
    126: {
        "id": 13,
        "vehicle_specification_id": 126,
        "name": "Hyundai Ioniq 5",
        "make": "Hyundai",
        "model": "Ioniq 5",
        "fuel_type": "Electric",
        "lowest_price_per_month": 399,
        "lowest_price_per_month_including_vat": 478.8,
        "p11d_cost": 41900,
        "is_featured": True,
        "image_url": "https://example.com/images/ioniq-5.jpg",
        "details": {
            "status": "retrieved",
            "body_style": "SUV",
            "number_of_doors": 5,
            "number_of_seats": 5,
            "zero_to_sixty_two_mph_in_seconds": 7.4,
            "luggage_capacity_seats_up_in_litres": 527,
            "luggage_capacity_seats_down_in_litres": 1587,
            "top_speed_in_mph": 115,
            "range_in_miles": 298,
            "range_in_km": 479,
            "weight_in_kg": 1910,
            "length_in_mm": 4635,
            "width_in_mm": 1890,
        },
        "colors": {
            "status": "retrieved",
            "colors": ["Atlas White", "Gravity Gold"],
        },
        "price_templates": [
            {
                "id": 103,
                "term_in_months": 36,
                "annual_mileage": 8000,
                "monthly_price": 399,
                "monthly_price_including_vat": 478.8,
                "maintenance_monthly_price": 29,
                "maintenance_monthly_price_including_vat": 34.8,
            }
        ],
    },
    127: {
        "id": 14,
        "vehicle_specification_id": 127,
        "name": "Kia EV6",
        "make": "Kia",
        "model": "EV6",
        "fuel_type": "Electric",
        "lowest_price_per_month": 445,
        "lowest_price_per_month_including_vat": 534,
        "p11d_cost": 46800,
        "is_featured": False,
        "image_url": "https://example.com/images/kia-ev6.jpg",
        "details": {
            "status": "retrieved",
            "body_style": "Crossover",
            "number_of_doors": 5,
            "number_of_seats": 5,
            "zero_to_sixty_two_mph_in_seconds": 7.3,
            "luggage_capacity_seats_up_in_litres": 490,
            "luggage_capacity_seats_down_in_litres": 1300,
            "top_speed_in_mph": 117,
            "range_in_miles": 328,
            "range_in_km": 528,
            "weight_in_kg": 1985,
            "length_in_mm": 4695,
            "width_in_mm": 1880,
        },
        "colors": {
            "status": "retrieved",
            "colors": ["Runway Red", "Snow White Pearl"],
        },
        "price_templates": [
            {
                "id": 104,
                "term_in_months": 48,
                "annual_mileage": 10000,
                "monthly_price": 445,
                "monthly_price_including_vat": 534,
                "maintenance_monthly_price": 31,
                "maintenance_monthly_price_including_vat": 37.2,
            }
        ],
    },
    128: {
        "id": 15,
        "vehicle_specification_id": 128,
        "name": "Tesla Model Y",
        "make": "Tesla",
        "model": "Model Y",
        "fuel_type": "Electric",
        "lowest_price_per_month": 530,
        "lowest_price_per_month_including_vat": 636,
        "p11d_cost": 53990,
        "is_featured": True,
        "image_url": "https://example.com/images/tesla-model-y.jpg",
        "details": {
            "status": "retrieved",
            "body_style": "SUV",
            "number_of_doors": 5,
            "number_of_seats": 5,
            "zero_to_sixty_two_mph_in_seconds": 5.0,
            "luggage_capacity_seats_up_in_litres": 854,
            "luggage_capacity_seats_down_in_litres": 2158,
            "top_speed_in_mph": 135,
            "range_in_miles": 331,
            "range_in_km": 533,
            "weight_in_kg": 1997,
            "length_in_mm": 4751,
            "width_in_mm": 1921,
        },
        "colors": {
            "status": "retrieved",
            "colors": ["Pearl White", "Midnight Silver"],
        },
        "price_templates": [
            {
                "id": 105,
                "term_in_months": 36,
                "annual_mileage": 12000,
                "monthly_price": 530,
                "monthly_price_including_vat": 636,
                "maintenance_monthly_price": 39,
                "maintenance_monthly_price_including_vat": 46.8,
            }
        ],
    },
}

QUOTE_STORE = {
    "Q-1001": {
        "id": "Q-1001",
        "vehicle_specification_id": 123,
        "term_in_months": 24,
        "annual_mileage": 8000,
        "tax_band_reference": "salary-sacrifice-band-one",
        "maintenance_included": True,
        "customer_reference": "CUST-ALPHA",
        "status": "draft",
    },
    "Q-1002": {
        "id": "Q-1002",
        "vehicle_specification_id": 126,
        "term_in_months": 36,
        "annual_mileage": 10000,
        "tax_band_reference": "salary-sacrifice-band-two",
        "maintenance_included": True,
        "customer_reference": "CUST-BRAVO",
        "status": "sent",
    },
    "Q-1003": {
        "id": "Q-1003",
        "vehicle_specification_id": 127,
        "term_in_months": 48,
        "annual_mileage": 10000,
        "tax_band_reference": "salary-sacrifice-band-one",
        "maintenance_included": False,
        "customer_reference": "CUST-CHARLIE",
        "status": "expired",
    },
    "Q-1004": {
        "id": "Q-1004",
        "vehicle_specification_id": 128,
        "term_in_months": 36,
        "annual_mileage": 12000,
        "tax_band_reference": "salary-sacrifice-band-three",
        "maintenance_included": True,
        "customer_reference": "CUST-DELTA",
        "status": "draft",
    },
}

RESERVATION_CONFLICT_VEHICLE_IDS = {125, 128}
RESERVATION_STORE = {
    "R-2001": {
        "id": "R-2001",
        "vehicle_specification_id": 123,
        "customer_reference": "CUST-ALPHA",
        "reservation_note": "Warm lead from broker.",
        "status": "confirmed",
    }
}


def build_vehicle_success_response(
    vehicle_specification_id: int,
    tax_band_reference: str,
    maintenance_included: bool,
) -> dict:
    vehicle_template = BROKER_VEHICLE_TEMPLATES[vehicle_specification_id]
    vehicle = deepcopy(vehicle_template)
    vehicle["vehicle_specification_id"] = vehicle_specification_id
    vehicle["prices"] = [
        _build_price(price_template, tax_band_reference, maintenance_included)
        for price_template in vehicle.pop("price_templates")
    ]
    return {
        "success": True,
        "message": "Vehicle retrieved successfully",
        "data": {
            "vehicle": vehicle,
        },
    }


def build_vehicle_prices_response(
    vehicle_specification_id: int,
    tax_band_reference: str,
    maintenance_included: bool,
) -> dict:
    vehicle_template = BROKER_VEHICLE_TEMPLATES[vehicle_specification_id]
    return {
        "success": True,
        "message": "Vehicle prices retrieved successfully",
        "data": {
            "vehicle_specification_id": vehicle_specification_id,
            "prices": [
                _build_price(price_template, tax_band_reference, maintenance_included)
                for price_template in vehicle_template["price_templates"]
            ],
        },
    }


def build_vehicle_list_response(items: list[dict], page: int, per_page: int, total: int) -> dict:
    return {
        "success": True,
        "message": "Vehicles retrieved successfully",
        "data": {
            "items": items,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": max(1, (total + per_page - 1) // per_page),
            },
        },
    }


def build_quote_success_response(quote: dict, message: str = "Quote retrieved successfully") -> dict:
    return {
        "success": True,
        "message": message,
        "data": {
            "quote": quote,
        },
    }


def build_reservation_success_response(reservation: dict) -> dict:
    return {
        "success": True,
        "message": "Vehicle reserved successfully",
        "data": {
            "reservation": reservation,
        },
    }


def build_conflict_response() -> dict:
    return {"message": "This vehicle is already reserved."}


def build_not_found_response() -> dict:
    return {"message": "No query results."}


def build_unauthenticated_response() -> dict:
    return {"message": "Unauthenticated."}


def build_forbidden_response() -> dict:
    return {"message": "Agent API access is not enabled for this broker."}


def vehicle_search_items() -> list[dict]:
    items = []
    for vehicle_specification_id, template in BROKER_VEHICLE_TEMPLATES.items():
        items.append(
            {
                "id": template["id"],
                "vehicle_specification_id": vehicle_specification_id,
                "name": template["name"],
                "make": template["make"],
                "model": template["model"],
                "fuel_type": template["fuel_type"],
                "lowest_price_per_month": template["lowest_price_per_month"],
                "lowest_price_per_month_including_vat": template["lowest_price_per_month_including_vat"],
                "is_featured": template["is_featured"],
                "image_url": template["image_url"],
                "details_status": template["details"]["status"],
                "colors_status": template["colors"]["status"],
            }
        )
    return items


def create_quote_record(
    vehicle_specification_id: int,
    term_in_months: int,
    annual_mileage: int,
    tax_band_reference: str,
    maintenance_included: bool,
    customer_reference: str,
) -> dict:
    next_number = max(int(key.split("-")[1]) for key in QUOTE_STORE) + 1 if QUOTE_STORE else 1001
    quote = {
        "id": f"Q-{next_number}",
        "vehicle_specification_id": vehicle_specification_id,
        "term_in_months": term_in_months,
        "annual_mileage": annual_mileage,
        "tax_band_reference": tax_band_reference,
        "maintenance_included": maintenance_included,
        "customer_reference": customer_reference,
        "status": "draft",
    }
    QUOTE_STORE[quote["id"]] = quote
    return quote


def create_reservation_record(vehicle_specification_id: int, customer_reference: str, reservation_note: str) -> dict:
    next_number = max(int(key.split("-")[1]) for key in RESERVATION_STORE) + 1 if RESERVATION_STORE else 2001
    reservation = {
        "id": f"R-{next_number}",
        "vehicle_specification_id": vehicle_specification_id,
        "customer_reference": customer_reference,
        "reservation_note": reservation_note,
        "status": "confirmed",
    }
    RESERVATION_STORE[reservation["id"]] = reservation
    return reservation


def _build_price(price_template: dict, tax_band_reference: str, maintenance_included: bool) -> dict:
    band = TAX_BAND_CONFIGS[tax_band_reference]

    base_monthly = float(price_template["monthly_price"])
    maintenance_monthly = float(price_template["maintenance_monthly_price"]) if maintenance_included else 0.0
    vat_price = round(base_monthly * 0.2, 2)
    lease_hand_back_vat = round(vat_price / 2, 2)
    maintenance_hand_back_vat = round(maintenance_monthly * 0.2, 2)
    inclusive_ev_lease_price = round(
        base_monthly + maintenance_monthly + vat_price - lease_hand_back_vat - maintenance_hand_back_vat,
        2,
    )
    tax_saving = round(base_monthly * band["tax_saving_percentage"] / 100, 2)
    employer_ni_saving = round(base_monthly * band["employer_ni_saving_percentage"] / 100, 2)
    employee_ni_saving = round(base_monthly * band["employee_ni_saving_percentage"] / 100, 2)
    bik_tax = round(base_monthly * band["bik_tax_percentage"] / 100, 2)
    employee_pays = round(max(inclusive_ev_lease_price - employer_ni_saving, 0), 2)
    net_lease_cost = round(max(inclusive_ev_lease_price - tax_saving - employee_ni_saving + bik_tax, 0), 2)

    monthly = {
        "business_lease_excluding_vat": base_monthly,
        "maintenance": maintenance_monthly,
        "vat_price": vat_price,
        "business_lease_hand_back_vat_price": lease_hand_back_vat,
        "maintenance_hand_back_vat_price": maintenance_hand_back_vat,
        "inclusive_ev_lease_price": inclusive_ev_lease_price,
        "ni_saving": employer_ni_saving,
        "employee_pays": employee_pays,
        "tax_saving": tax_saving,
        "employee_ni_saving": employee_ni_saving,
        "bik_tax": bik_tax,
        "net_lease_cost": net_lease_cost,
    }
    yearly = {key: round(value * 12, 2) for key, value in monthly.items()}
    annual_saving_amount = round((tax_saving + employee_ni_saving) * 12, 2)
    overall_saving_amount = round(annual_saving_amount * (price_template["term_in_months"] / 12), 2)
    gross_yearly_cost = yearly["inclusive_ev_lease_price"] or 1
    annual_saving_percentage = round((annual_saving_amount / gross_yearly_cost) * 100, 1)

    return {
        "id": price_template["id"],
        "term_in_months": price_template["term_in_months"],
        "annual_mileage": price_template["annual_mileage"],
        "monthly_price": base_monthly,
        "monthly_price_including_vat": float(price_template["monthly_price_including_vat"]),
        "maintenance_monthly_price": maintenance_monthly,
        "maintenance_monthly_price_including_vat": round(maintenance_monthly * 1.2, 2),
        "salary_sacrifice_calculations": {
            "monthly": monthly,
            "yearly": yearly,
            "annual_saving_percentage": annual_saving_percentage,
            "annual_saving_amount": annual_saving_amount,
            "overall_saving_amount": overall_saving_amount,
            "tax_saving_percentage": band["tax_saving_percentage"],
            "employer_ni_saving_percentage": band["employer_ni_saving_percentage"],
            "employee_ni_saving_percentage": band["employee_ni_saving_percentage"],
            "bik_tax_percentage": band["bik_tax_percentage"],
        },
    }
