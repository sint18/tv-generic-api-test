from __future__ import annotations

from fastapi import FastAPI

from app.mock_data import CARS, CUSTOMERS, ORDERS
from app.schemas import CarRecord, CustomerRecord, ListResponse, OrderRecord

app = FastAPI(
    title="Mock Customer Database API",
    version="0.2.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.get("/cars", response_model=ListResponse[CarRecord])
async def cars_endpoint(
    carId: str | None = None,
    make: str | None = None,
    model: str | None = None,
    year: int | None = None,
    status: str | None = None,
) -> ListResponse[CarRecord]:
    return list_cars(carId=carId, make=make, model=model, year=year, status=status)


@app.get("/customers", response_model=ListResponse[CustomerRecord])
async def customers_endpoint(
    customerId: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    name: str | None = None,
) -> ListResponse[CustomerRecord]:
    return list_customers(customerId=customerId, email=email, phone=phone, name=name)


@app.get("/orders", response_model=ListResponse[OrderRecord])
async def orders_endpoint(
    orderId: str | None = None,
    customerId: str | None = None,
    status: str | None = None,
) -> ListResponse[OrderRecord]:
    return list_orders(orderId=orderId, customerId=customerId, status=status)


def list_cars(
    carId: str | None = None,
    make: str | None = None,
    model: str | None = None,
    year: int | None = None,
    status: str | None = None,
) -> ListResponse[CarRecord]:
    items = []
    for car in CARS:
        if carId and car.carId != carId:
            continue
        if make and car.make.lower() != make.lower():
            continue
        if model and car.model.lower() != model.lower():
            continue
        if year is not None and car.year != year:
            continue
        if status and car.status.lower() != status.lower():
            continue
        items.append(car)
    return ListResponse(items=items, count=len(items))


def list_customers(
    customerId: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    name: str | None = None,
) -> ListResponse[CustomerRecord]:
    items = []
    for customer in CUSTOMERS:
        if customerId and customer.customerId != customerId:
            continue
        if email and customer.email.lower() != email.lower():
            continue
        if phone and customer.phone != phone:
            continue
        if name:
            full_name = f"{customer.firstName} {customer.lastName}".lower()
            if name.lower() not in full_name:
                continue
        items.append(customer)
    return ListResponse(items=items, count=len(items))


def list_orders(
    orderId: str | None = None,
    customerId: str | None = None,
    status: str | None = None,
) -> ListResponse[OrderRecord]:
    items = []
    for order in ORDERS:
        if orderId and order.orderId != orderId:
            continue
        if customerId and order.customerId != customerId:
            continue
        if status and order.status.lower() != status.lower():
            continue
        items.append(order)
    return ListResponse(items=items, count=len(items))
