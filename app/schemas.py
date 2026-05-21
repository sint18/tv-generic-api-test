from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class MessageResponse(BaseModel):
    message: str


class BrokerVehicleQuery(BaseModel):
    tax_band_reference: str
    maintenance_included: bool = True


class VehicleLookupRequest(BaseModel):
    vehicle_specification_id: int
    tax_band_reference: str
    maintenance_included: bool = True


class Breakdown(BaseModel):
    business_lease_excluding_vat: float
    maintenance: float
    vat_price: float
    business_lease_hand_back_vat_price: float
    maintenance_hand_back_vat_price: float
    inclusive_ev_lease_price: float
    ni_saving: float
    employee_pays: float
    tax_saving: float
    employee_ni_saving: float
    bik_tax: float
    net_lease_cost: float


class SalarySacrificeCalculations(BaseModel):
    monthly: Breakdown
    yearly: Breakdown
    annual_saving_percentage: float
    annual_saving_amount: float
    overall_saving_amount: float
    tax_saving_percentage: int
    employer_ni_saving_percentage: int
    employee_ni_saving_percentage: int
    bik_tax_percentage: int


class VehiclePrice(BaseModel):
    id: int
    term_in_months: int
    annual_mileage: int
    monthly_price: float
    monthly_price_including_vat: float
    maintenance_monthly_price: float
    maintenance_monthly_price_including_vat: float
    salary_sacrifice_calculations: SalarySacrificeCalculations


class VehicleSuccessResponse(BaseModel):
    success: Literal[True]
    message: str
    data: dict
