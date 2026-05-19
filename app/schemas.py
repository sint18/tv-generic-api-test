from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field


class OperationDefinition(BaseModel):
    key: str
    title: str
    description: str
    inputSchema: dict


class DiscoverOperationsResponse(BaseModel):
    operations: list[OperationDefinition]


class VapiToolResult(BaseModel):
    toolCallId: str
    result: dict | None = None
    error: dict | str | None = None


class VapiToolResponse(BaseModel):
    results: list[VapiToolResult]


class FlattenedRunOperationRequest(BaseModel):
    assistantId: str | None = None
    teamId: str | None = None
    operationKey: str = Field(min_length=1)
    input: dict = Field(default_factory=dict)


class ToolCallFunction(BaseModel):
    name: str | None = None
    arguments: dict | str | None = None


class ToolCall(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str | None = None
    type: str | None = None
    name: str | None = None
    arguments: dict | str | None = None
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
    input: dict = Field(default_factory=dict)


class PendingToolCall(BaseModel):
    toolCallId: str | None = None
    assistantId: str | None = None
    teamId: str | None = None
    operationKey: str
    input: dict = Field(default_factory=dict)


class CarRecord(BaseModel):
    carId: str
    vin: str
    make: str
    model: str
    year: int
    color: str
    status: str
    customerId: str | None = None


class CustomerRecord(BaseModel):
    customerId: str
    firstName: str
    lastName: str
    email: str
    phone: str
    orderCount: int


class OrderRecord(BaseModel):
    orderId: str
    customerId: str
    carId: str
    status: str
    createdAt: str
    summary: str


T = TypeVar("T", bound=BaseModel)


class ListResponse(BaseModel, Generic[T]):
    items: list[T]
    count: int
