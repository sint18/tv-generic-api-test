from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class MessageResponse(BaseModel):
    message: str


class QuoteCreateRequest(BaseModel):
    vehicle_specification_id: int
    term_in_months: int = Field(ge=12, le=60)
    annual_mileage: int = Field(ge=5000, le=30000)
    tax_band_reference: str
    maintenance_included: bool = True
    customer_reference: str = Field(min_length=1)


class ReservationRequest(BaseModel):
    customer_reference: str = Field(min_length=1)
    reservation_note: str = Field(min_length=1)


class VehicleSuccessResponse(BaseModel):
    success: Literal[True]
    message: str
    data: dict
