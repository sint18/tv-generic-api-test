from __future__ import annotations

import json
from typing import Any

from fastapi import HTTPException
from pydantic import ValidationError

from app.mock_data import ORDER_DETAILS, OPERATIONS
from app.schemas import (
    FlattenedRunOperationRequest,
    GetOrderInput,
    ListOrdersInput,
    ListOrdersResult,
    NormalizedRunOperationRequest,
    OrderSummary,
    PendingToolCall,
    RunOperationResponse,
    VapiToolResponse,
    VapiToolResult,
    VapiWebhookPayload,
)


def get_operations():
    return OPERATIONS


def normalize_run_operation_payload(payload: dict[str, Any]) -> NormalizedRunOperationRequest:
    if "operationKey" in payload:
        try:
            flattened = FlattenedRunOperationRequest.model_validate(payload)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors()) from exc
        return NormalizedRunOperationRequest.model_validate(flattened.model_dump())

    try:
        webhook_payload = VapiWebhookPayload.model_validate(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc

    if webhook_payload.message is None or not webhook_payload.message.toolCallList:
        raise HTTPException(
            status_code=400,
            detail="Unable to extract operation arguments from payload: message.toolCallList is missing.",
        )

    for tool_call in webhook_payload.message.toolCallList:
        arguments = tool_call.function.arguments
        parsed_arguments = _parse_arguments(arguments)
        if parsed_arguments is None:
            continue

        if "operationKey" not in parsed_arguments:
            continue

        normalized_data = {
            "assistantId": webhook_payload.assistantId,
            "teamId": webhook_payload.teamId,
            "operationKey": parsed_arguments["operationKey"],
            "input": parsed_arguments.get("input", {}),
        }
        try:
            return NormalizedRunOperationRequest.model_validate(normalized_data)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors()) from exc

    raise HTTPException(
        status_code=400,
        detail="Unable to extract operationKey and input from message.toolCallList arguments.",
    )


def extract_tool_calls(payload: dict[str, Any]) -> list[PendingToolCall]:
    try:
        webhook_payload = VapiWebhookPayload.model_validate(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc

    if webhook_payload.message is None or not webhook_payload.message.toolCallList:
        raise HTTPException(
            status_code=400,
            detail="Unable to extract tool calls from payload: message.toolCallList is missing.",
        )

    pending_calls: list[PendingToolCall] = []
    for tool_call in webhook_payload.message.toolCallList:
        parsed_arguments = _parse_arguments(_get_tool_call_arguments(tool_call))
        if parsed_arguments is None:
            pending_calls.append(
                PendingToolCall(
                    toolCallId=tool_call.id,
                    assistantId=webhook_payload.assistantId,
                    teamId=webhook_payload.teamId,
                    operationKey="",
                    input={},
                )
            )
            continue

        pending_calls.append(
            PendingToolCall(
                toolCallId=tool_call.id,
                assistantId=webhook_payload.assistantId,
                teamId=webhook_payload.teamId,
                operationKey=str(parsed_arguments.get("operationKey", "")),
                input=parsed_arguments.get("input", {}),
            )
        )

    return pending_calls


def run_operation(normalized_request: NormalizedRunOperationRequest) -> RunOperationResponse:
    if normalized_request.operationKey == "orders.list":
        filters = ListOrdersInput.model_validate(normalized_request.input)
        items = []
        for order in ORDER_DETAILS.values():
            if filters.customerName and filters.customerName.lower() not in order.customerName.lower():
                continue
            if filters.email and filters.email.lower() != order.email.lower():
                continue
            if filters.phone and filters.phone != order.phone:
                continue
            items.append(OrderSummary.model_validate(order.model_dump()))

        result = ListOrdersResult(items=items, count=len(items))
        return RunOperationResponse(
            success=True,
            operationKey="orders.list",
            result=result.model_dump(),
        )

    if normalized_request.operationKey == "orders.get":
        try:
            operation_input = GetOrderInput.model_validate(normalized_request.input)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors()) from exc

        order = ORDER_DETAILS.get(operation_input.orderId)
        if order is None:
            raise HTTPException(
                status_code=404,
                detail=f"Order not found for orderId '{operation_input.orderId}'.",
            )

        return RunOperationResponse(
            success=True,
            operationKey="orders.get",
            result=order.model_dump(exclude={"phone"}),
        )

    raise HTTPException(
        status_code=400,
        detail=f"Unsupported operationKey '{normalized_request.operationKey}'.",
    )


def build_vapi_discover_response(payload: dict[str, Any]) -> VapiToolResponse:
    tool_calls = extract_tool_calls(payload)
    operations_payload = {"operations": [operation.model_dump() for operation in get_operations()]}

    return VapiToolResponse(
        results=[
            VapiToolResult(
                toolCallId=tool_call.toolCallId or "unknown-tool-call-id",
                result=operations_payload,
            )
            for tool_call in tool_calls
        ]
    )


def build_vapi_run_operation_response(payload: dict[str, Any]) -> VapiToolResponse:
    tool_calls = extract_tool_calls(payload)
    results: list[VapiToolResult] = []

    for tool_call in tool_calls:
        if not tool_call.toolCallId:
            results.append(
                VapiToolResult(
                    toolCallId="unknown-tool-call-id",
                    error={"message": "Missing tool call ID in Vapi payload."},
                )
            )
            continue

        if not tool_call.operationKey:
            results.append(
                VapiToolResult(
                    toolCallId=tool_call.toolCallId,
                    error={"message": "Unable to extract operationKey from tool call arguments."},
                )
            )
            continue

        try:
            operation_response = run_operation(
                NormalizedRunOperationRequest(
                    assistantId=tool_call.assistantId,
                    teamId=tool_call.teamId,
                    operationKey=tool_call.operationKey,
                    input=tool_call.input,
                )
            )
        except HTTPException as exc:
            results.append(
                VapiToolResult(
                    toolCallId=tool_call.toolCallId,
                    error={"message": _to_single_line_error(exc.detail)},
                )
            )
            continue

        results.append(
            VapiToolResult(
                toolCallId=tool_call.toolCallId,
                result=operation_response.model_dump(),
            )
        )

    return VapiToolResponse(results=results)


def _parse_arguments(arguments: dict[str, Any] | str | None) -> dict[str, Any] | None:
    if isinstance(arguments, dict):
        return arguments

    if isinstance(arguments, str):
        try:
            parsed = json.loads(arguments)
        except json.JSONDecodeError as exc:
            raise HTTPException(
                status_code=400,
                detail="Tool call arguments are not valid JSON.",
            ) from exc
        if not isinstance(parsed, dict):
            raise HTTPException(
                status_code=400,
                detail="Tool call arguments JSON must decode to an object.",
            )
        return parsed

    return None


def _get_tool_call_arguments(tool_call) -> dict[str, Any] | str | None:
    if tool_call.function is not None:
        return tool_call.function.arguments
    return tool_call.arguments
def _to_single_line_error(detail: Any) -> str:
    if isinstance(detail, str):
        return " ".join(detail.splitlines())
    return json.dumps(detail, separators=(",", ":"), ensure_ascii=True)
