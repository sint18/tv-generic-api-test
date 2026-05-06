from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class OperationDefinition(BaseModel):
    key: str
    title: str
    description: str
    inputSchema: dict[str, Any]


class DiscoverOperationsResponse(BaseModel):
    operations: list[OperationDefinition]


class VapiToolResult(BaseModel):
    toolCallId: str
    result: dict[str, Any] | None = None
    error: dict[str, Any] | str | None = None


class VapiToolResponse(BaseModel):
    results: list[VapiToolResult]


class OrderSummary(BaseModel):
    orderId: str
    customerName: str
    email: str
    phone: str
    status: str


class OrderItem(BaseModel):
    name: str
    quantity: int
    price: float


class OrderDetail(OrderSummary):
    items: list[OrderItem]
    total: float


class ListOrdersInput(BaseModel):
    customerName: str | None = None
    email: str | None = None
    phone: str | None = None


class GetOrderInput(BaseModel):
    orderId: str = Field(min_length=1)


class ListOrdersResult(BaseModel):
    items: list[OrderSummary]
    count: int


class RunOperationResponse(BaseModel):
    success: bool
    operationKey: str
    result: dict[str, Any]


class FlattenedRunOperationRequest(BaseModel):
    assistantId: str | None = None
    teamId: str | None = None
    operationKey: str = Field(min_length=1)
    input: dict[str, Any] = Field(default_factory=dict)


class ToolCallFunction(BaseModel):
    name: str | None = None
    arguments: dict[str, Any] | str | None = None


class ToolCall(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str | None = None
    type: str | None = None
    name: str | None = None
    arguments: dict[str, Any] | str | None = None
    function: ToolCallFunction | None = None


class VapiMessage(BaseModel):
    model_config = ConfigDict(extra="allow")

    toolCallList: list[ToolCall] = Field(default_factory=list)


class VapiWebhookPayload(BaseModel):
    model_config = ConfigDict(extra="allow")

    assistantId: str | None = None
    teamId: str | None = None
    message: VapiMessage | None = None


class NormalizedRunOperationRequest(BaseModel):
    assistantId: str | None = None
    teamId: str | None = None
    operationKey: str
    input: dict[str, Any] = Field(default_factory=dict)


class PendingToolCall(BaseModel):
    toolCallId: str | None = None
    assistantId: str | None = None
    teamId: str | None = None
    operationKey: str
    input: dict[str, Any] = Field(default_factory=dict)
