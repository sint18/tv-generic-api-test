from __future__ import annotations

import json
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request, Security, status
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.mock_data import (
    BROKER_VEHICLE_TEMPLATES,
    DISABLED_BROKER_TOKEN,
    TAX_BAND_CONFIGS,
    VALID_BROKER_TOKEN,
    build_forbidden_response,
    build_not_found_response,
    build_unauthenticated_response,
    build_vehicle_success_response,
)
from app.schemas import MessageResponse, VehicleSuccessResponse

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
        }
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
    if exc.status_code in {401, 403, 404} and isinstance(exc.detail, str):
        return JSONResponse(status_code=exc.status_code, content={"message": exc.detail})
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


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
        401: {
            "model": MessageResponse,
            "content": {"application/json": {"example": build_unauthenticated_response()}},
        },
        403: {
            "model": MessageResponse,
            "content": {"application/json": {"example": build_forbidden_response()}},
        },
        404: {
            "model": MessageResponse,
            "content": {"application/json": {"example": build_not_found_response()}},
        },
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


def get_broker_vehicle(
    vehicle_specification_id: int,
    tax_band_reference: str,
    maintenance_included: bool = True,
) -> dict[str, Any]:
    if not tax_band_reference.startswith("salary-sacrifice-band-") or tax_band_reference not in TAX_BAND_CONFIGS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="The tax_band_reference must start with `salary-sacrifice-band-` and be a supported band.",
        )

    if vehicle_specification_id not in BROKER_VEHICLE_TEMPLATES:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=build_not_found_response()["message"])

    return build_vehicle_success_response(vehicle_specification_id, tax_band_reference, maintenance_included)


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
    bearer_config = security_schemes.pop("HTTPBearer", None)
    security_schemes["default"] = {
        "type": "http",
        "scheme": "bearer",
        "description": "Use the Bearer token provided by your administrator.",
        **({} if bearer_config is None else {}),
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
    vehicle_path["get"]["security"] = [{"default": []}]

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
