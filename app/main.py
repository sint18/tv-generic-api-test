from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request

from app.logging_utils import log_payload
from app.operations import (
    build_vapi_discover_response,
    build_vapi_run_operation_response,
    get_operations,
    normalize_run_operation_payload,
    run_operation,
)
from app.schemas import DiscoverOperationsResponse, RunOperationResponse, VapiToolResponse

app = FastAPI(
    title="Minimal Vapi Operations API",
    version="0.1.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


@app.post("/discover-operations", response_model=DiscoverOperationsResponse | VapiToolResponse)
async def discover_operations(request: Request) -> DiscoverOperationsResponse | VapiToolResponse:
    payload = await _read_json_payload(request)
    return handle_discover_operations(payload)


@app.post("/run-operation", response_model=RunOperationResponse | VapiToolResponse)
async def run_operation_endpoint(request: Request) -> RunOperationResponse | VapiToolResponse:
    payload = await _read_json_payload(request)
    return handle_run_operation(payload)


def handle_discover_operations(payload: dict[str, Any]) -> DiscoverOperationsResponse | VapiToolResponse:
    log_payload("discover-operations", payload)
    if _is_vapi_tool_request(payload):
        return build_vapi_discover_response(payload)
    return DiscoverOperationsResponse(operations=get_operations())


def handle_run_operation(payload: dict[str, Any]) -> RunOperationResponse | VapiToolResponse:
    log_payload("run-operation", payload)
    if _is_vapi_tool_request(payload):
        return build_vapi_run_operation_response(payload)
    normalized_request = normalize_run_operation_payload(payload)
    return run_operation(normalized_request)


async def _read_json_payload(request: Request) -> dict[str, Any]:
    try:
        payload = await request.json()
    except Exception as exc:  # pragma: no cover - FastAPI/Starlette JSON parsing detail
        raise HTTPException(status_code=400, detail="Request body must be valid JSON.") from exc

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Request body must be a JSON object.")

    return payload


def _is_vapi_tool_request(payload: dict[str, Any]) -> bool:
    message = payload.get("message")
    return isinstance(message, dict) and isinstance(message.get("toolCallList"), list)
