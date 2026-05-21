from __future__ import annotations

import json
from typing import Any

from fastapi import Body, FastAPI, HTTPException, Query, Request, Security, status
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.mock_data import (
    BROKER_VEHICLE_TEMPLATES,
    DISABLED_BROKER_TOKEN,
    QUOTE_STORE,
    RESERVATION_CONFLICT_VEHICLE_IDS,
    TAX_BAND_CONFIGS,
    VALID_BROKER_TOKEN,
    build_conflict_response,
    build_forbidden_response,
    build_not_found_response,
    build_quote_success_response,
    build_reservation_success_response,
    build_unauthenticated_response,
    build_vehicle_list_response,
    build_vehicle_prices_response,
    build_vehicle_success_response,
    create_quote_record,
    create_reservation_record,
    vehicle_search_items,
)
from app.schemas import MessageResponse, QuoteCreateRequest, ReservationRequest, VehicleSuccessResponse

app = FastAPI(
    title="Calas Agent API",
    description="Agent API documentation. Authenticate using a Bearer token in the Authorization header.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    servers=[{"url": "https://electriccarorganisation.co.uk"}],
    openapi_tags=[
        {
            "name": "Broker Agent - Vehicles",
            "description": "\nAPIs for retrieving a broker vehicle by vehicle specification.",
        },
        {
            "name": "Broker Agent - Quotes",
            "description": "\nAPIs for creating and retrieving mock broker quotes.",
        },
        {
            "name": "Broker Agent - Reservations",
            "description": "\nAPIs for reserving mock broker vehicles.",
        },
    ],
)

bearer_scheme = HTTPBearer(auto_error=False)


def authorize_broker_request(
    credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme),
) -> None:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=build_unauthenticated_response()["message"])

    if credentials.credentials == DISABLED_BROKER_TOKEN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=build_forbidden_response()["message"])

    if credentials.credentials != VALID_BROKER_TOKEN:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=build_unauthenticated_response()["message"])


@app.get("/openapi.yaml", include_in_schema=False)
async def openapi_yaml() -> PlainTextResponse:
    return PlainTextResponse(_to_yaml(app.openapi()), media_type="application/yaml")


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    if exc.status_code in {401, 403, 404, 409} and isinstance(exc.detail, str):
        return JSONResponse(status_code=exc.status_code, content={"message": exc.detail})
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get(
    "/api/agent/broker/vehicles",
    tags=["Broker Agent - Vehicles"],
    summary="List broker vehicles.",
    responses={
        401: {"model": MessageResponse, "content": {"application/json": {"example": build_unauthenticated_response()}}},
        403: {"model": MessageResponse, "content": {"application/json": {"example": build_forbidden_response()}}},
    },
)
async def list_broker_vehicles_endpoint(
    make: str | None = None,
    model: str | None = None,
    fuel_type: str | None = None,
    is_featured: bool | None = None,
    min_price_per_month: float | None = Query(default=None, ge=0),
    max_price_per_month: float | None = Query(default=None, ge=0),
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=10, ge=1, le=50),
    _: None = Security(authorize_broker_request),
) -> dict[str, Any]:
    return list_broker_vehicles(
        make=make,
        model=model,
        fuel_type=fuel_type,
        is_featured=is_featured,
        min_price_per_month=min_price_per_month,
        max_price_per_month=max_price_per_month,
        page=page,
        per_page=per_page,
    )


@app.get(
    "/api/agent/broker/vehicles/{id}",
    response_model=VehicleSuccessResponse,
    tags=["Broker Agent - Vehicles"],
    summary="Get a broker vehicle.",
    description=(
        "Returns the first public broker rate-sheet vehicle linked to the supplied "
        "vehicle specification for the authenticated broker. The response includes "
        "vehicle specification data, detail and color retrieval statuses, and "
        "salary sacrifice calculations for every available price."
    ),
    responses={
        200: {
            "content": {
                "application/json": {
                    "schema": {
                        "oneOf": [
                            {
                                "description": "Success - details and colors retrieved",
                                "type": "object",
                                "example": build_vehicle_success_response(123, "salary-sacrifice-band-one", True),
                            },
                            {
                                "description": "Success - details pending, prices available",
                                "type": "object",
                                "example": build_vehicle_success_response(124, "salary-sacrifice-band-one", True),
                            },
                            {
                                "description": "Success - details failed, prices available",
                                "type": "object",
                                "example": build_vehicle_success_response(125, "salary-sacrifice-band-one", True),
                            },
                        ]
                    }
                }
            }
        },
        401: {"model": MessageResponse, "content": {"application/json": {"example": build_unauthenticated_response()}}},
        403: {"model": MessageResponse, "content": {"application/json": {"example": build_forbidden_response()}}},
        404: {"model": MessageResponse, "content": {"application/json": {"example": build_not_found_response()}}},
    },
)
async def get_broker_vehicle_endpoint(
    id: int,
    tax_band_reference: str = Query(
        ...,
        description="The tax band reference used to calculate every returned price. Must start with `salary-sacrifice-band-`.",
        example="salary-sacrifice-band-one",
    ),
    maintenance_included: bool = Query(
        True,
        description="Whether maintenance should be included in every returned calculation. Defaults to true.",
    ),
    _: None = Security(authorize_broker_request),
) -> dict[str, Any]:
    return get_broker_vehicle(id, tax_band_reference, maintenance_included)


@app.get(
    "/api/agent/broker/vehicles/{id}/prices",
    tags=["Broker Agent - Vehicles"],
    summary="Get broker vehicle prices.",
    responses={
        401: {"model": MessageResponse, "content": {"application/json": {"example": build_unauthenticated_response()}}},
        403: {"model": MessageResponse, "content": {"application/json": {"example": build_forbidden_response()}}},
        404: {"model": MessageResponse, "content": {"application/json": {"example": build_not_found_response()}}},
    },
)
async def get_broker_vehicle_prices_endpoint(
    id: int,
    tax_band_reference: str = Query(..., example="salary-sacrifice-band-one"),
    maintenance_included: bool = Query(True),
    _: None = Security(authorize_broker_request),
) -> dict[str, Any]:
    return get_broker_vehicle_prices(id, tax_band_reference, maintenance_included)


@app.post(
    "/api/agent/broker/quotes",
    tags=["Broker Agent - Quotes"],
    summary="Create a broker quote.",
    responses={
        401: {"model": MessageResponse, "content": {"application/json": {"example": build_unauthenticated_response()}}},
        403: {"model": MessageResponse, "content": {"application/json": {"example": build_forbidden_response()}}},
        404: {"model": MessageResponse, "content": {"application/json": {"example": build_not_found_response()}}},
    },
)
async def create_quote_endpoint(
    payload: QuoteCreateRequest = Body(...),
    _: None = Security(authorize_broker_request),
) -> dict[str, Any]:
    return create_quote(payload)


@app.get(
    "/api/agent/broker/quotes/{id}",
    tags=["Broker Agent - Quotes"],
    summary="Get a broker quote.",
    responses={
        401: {"model": MessageResponse, "content": {"application/json": {"example": build_unauthenticated_response()}}},
        403: {"model": MessageResponse, "content": {"application/json": {"example": build_forbidden_response()}}},
        404: {"model": MessageResponse, "content": {"application/json": {"example": build_not_found_response()}}},
    },
)
async def get_quote_endpoint(
    id: str,
    _: None = Security(authorize_broker_request),
) -> dict[str, Any]:
    return get_quote(id)


@app.post(
    "/api/agent/broker/vehicles/{id}/reserve",
    tags=["Broker Agent - Reservations"],
    summary="Reserve a broker vehicle.",
    responses={
        401: {"model": MessageResponse, "content": {"application/json": {"example": build_unauthenticated_response()}}},
        403: {"model": MessageResponse, "content": {"application/json": {"example": build_forbidden_response()}}},
        404: {"model": MessageResponse, "content": {"application/json": {"example": build_not_found_response()}}},
        409: {"model": MessageResponse, "content": {"application/json": {"example": build_conflict_response()}}},
    },
)
async def reserve_vehicle_endpoint(
    id: int,
    payload: ReservationRequest = Body(...),
    _: None = Security(authorize_broker_request),
) -> dict[str, Any]:
    return reserve_vehicle(id, payload)


def list_broker_vehicles(
    make: str | None = None,
    model: str | None = None,
    fuel_type: str | None = None,
    is_featured: bool | None = None,
    min_price_per_month: float | None = None,
    max_price_per_month: float | None = None,
    page: int = 1,
    per_page: int = 10,
) -> dict[str, Any]:
    items = []
    for vehicle in vehicle_search_items():
        if make and vehicle["make"].lower() != make.lower():
            continue
        if model and vehicle["model"].lower() != model.lower():
            continue
        if fuel_type and vehicle["fuel_type"].lower() != fuel_type.lower():
            continue
        if is_featured is not None and vehicle["is_featured"] != is_featured:
            continue
        if min_price_per_month is not None and vehicle["lowest_price_per_month"] < min_price_per_month:
            continue
        if max_price_per_month is not None and vehicle["lowest_price_per_month"] > max_price_per_month:
            continue
        items.append(vehicle)

    total = len(items)
    start = (page - 1) * per_page
    end = start + per_page
    return build_vehicle_list_response(items[start:end], page, per_page, total)


def get_broker_vehicle(
    vehicle_specification_id: int,
    tax_band_reference: str,
    maintenance_included: bool = True,
) -> dict[str, Any]:
    validate_tax_band_reference(tax_band_reference)

    if vehicle_specification_id not in BROKER_VEHICLE_TEMPLATES:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=build_not_found_response()["message"])

    return build_vehicle_success_response(vehicle_specification_id, tax_band_reference, maintenance_included)


def get_broker_vehicle_prices(
    vehicle_specification_id: int,
    tax_band_reference: str,
    maintenance_included: bool = True,
) -> dict[str, Any]:
    validate_tax_band_reference(tax_band_reference)

    if vehicle_specification_id not in BROKER_VEHICLE_TEMPLATES:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=build_not_found_response()["message"])

    return build_vehicle_prices_response(vehicle_specification_id, tax_band_reference, maintenance_included)


def create_quote(payload: QuoteCreateRequest) -> dict[str, Any]:
    validate_tax_band_reference(payload.tax_band_reference)

    if payload.vehicle_specification_id not in BROKER_VEHICLE_TEMPLATES:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=build_not_found_response()["message"])

    if payload.term_in_months not in {24, 36, 48}:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Supported terms are 24, 36, or 48 months.")

    quote = create_quote_record(
        vehicle_specification_id=payload.vehicle_specification_id,
        term_in_months=payload.term_in_months,
        annual_mileage=payload.annual_mileage,
        tax_band_reference=payload.tax_band_reference,
        maintenance_included=payload.maintenance_included,
        customer_reference=payload.customer_reference,
    )
    quote["pricing_preview"] = get_broker_vehicle_prices(
        payload.vehicle_specification_id,
        payload.tax_band_reference,
        payload.maintenance_included,
    )["data"]["prices"][0]
    return build_quote_success_response(quote, message="Quote created successfully")


def get_quote(quote_id: str) -> dict[str, Any]:
    quote = QUOTE_STORE.get(quote_id)
    if quote is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=build_not_found_response()["message"])
    return build_quote_success_response(quote)


def reserve_vehicle(vehicle_specification_id: int, payload: ReservationRequest) -> dict[str, Any]:
    if vehicle_specification_id not in BROKER_VEHICLE_TEMPLATES:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=build_not_found_response()["message"])

    if vehicle_specification_id in RESERVATION_CONFLICT_VEHICLE_IDS:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=build_conflict_response()["message"])

    reservation = create_reservation_record(vehicle_specification_id, payload.customer_reference, payload.reservation_note)
    return build_reservation_success_response(reservation)


def validate_tax_band_reference(tax_band_reference: str) -> None:
    if not tax_band_reference.startswith("salary-sacrifice-band-") or tax_band_reference not in TAX_BAND_CONFIGS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="The tax_band_reference must start with `salary-sacrifice-band-` and be a supported band.",
        )


def custom_openapi() -> dict[str, Any]:
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        tags=app.openapi_tags,
        servers=app.servers,
    )

    security_schemes = openapi_schema.setdefault("components", {}).setdefault("securitySchemes", {})
    security_schemes.pop("HTTPBearer", None)
    security_schemes["default"] = {
        "type": "http",
        "scheme": "bearer",
        "description": "Use the Bearer token provided by your administrator.",
    }
    openapi_schema["security"] = [{"default": []}]

    vehicle_path = openapi_schema["paths"]["/api/agent/broker/vehicles/{id}"]
    vehicle_path["parameters"] = [
        {
            "in": "path",
            "name": "id",
            "description": "The vehicle specification ID from the {vehicle} route segment, not the returned rate sheet vehicle ID.",
            "example": 123,
            "required": True,
            "schema": {"type": "integer"},
        }
    ]

    for path_item in openapi_schema["paths"].values():
        for method_name, operation in path_item.items():
            if isinstance(operation, dict):
                operation["security"] = [{"default": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


def _to_yaml(value: object, indent: int = 0) -> str:
    prefix = "  " * indent

    if isinstance(value, dict):
        if not value:
            return "{}"

        lines: list[str] = []
        for key, nested_value in value.items():
            rendered_key = _yaml_scalar(str(key))
            if isinstance(nested_value, (dict, list)):
                lines.append(f"{prefix}{rendered_key}:")
                lines.append(_to_yaml(nested_value, indent + 1))
            else:
                lines.append(f"{prefix}{rendered_key}: {_yaml_scalar(nested_value)}")
        return "\n".join(lines)

    if isinstance(value, list):
        if not value:
            return f"{prefix}[]"

        lines = []
        for item in value:
            if isinstance(item, (dict, list)):
                lines.append(f"{prefix}-")
                lines.append(_to_yaml(item, indent + 1))
            else:
                lines.append(f"{prefix}- {_yaml_scalar(item)}")
        return "\n".join(lines)

    return f"{prefix}{_yaml_scalar(value)}"


def _yaml_scalar(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)

    text = str(value)
    if text == "" or any(char in text for char in ":#[]{}&*!|>'\"%@`\\\n\t") or text.strip() != text:
        return json.dumps(text)
    return text
