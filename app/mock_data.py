from app.schemas import CarRecord, CustomerRecord, OrderRecord


CARS = [
    CarRecord(
        carId="CAR-1001",
        vin="1HGCM82633A123451",
        make="Toyota",
        model="Corolla",
        year=2022,
        color="Blue",
        status="assigned",
        customerId="CUST-1001",
    ),
    CarRecord(
        carId="CAR-1002",
        vin="5YJ3E1EA8KF123452",
        make="Tesla",
        model="Model 3",
        year=2023,
        color="White",
        status="available",
        customerId=None,
    ),
    CarRecord(
        carId="CAR-1003",
        vin="WBA8E9G57GNU12345",
        make="BMW",
        model="320i",
        year=2021,
        color="Black",
        status="maintenance",
        customerId=None,
    ),
    CarRecord(
        carId="CAR-1004",
        vin="JH4KA9650MC123456",
        make="Honda",
        model="Civic",
        year=2020,
        color="Red",
        status="assigned",
        customerId="CUST-1003",
    ),
]


ORDERS = [
    OrderRecord(
        orderId="ORD-2001",
        customerId="CUST-1001",
        carId="CAR-1001",
        status="shipped",
        createdAt="2026-04-11T10:15:00Z",
        summary="Winter tires and scheduled delivery",
    ),
    OrderRecord(
        orderId="ORD-2002",
        customerId="CUST-1002",
        carId="CAR-1002",
        status="processing",
        createdAt="2026-04-17T14:45:00Z",
        summary="Lease paperwork review",
    ),
    OrderRecord(
        orderId="ORD-2003",
        customerId="CUST-1003",
        carId="CAR-1004",
        status="delivered",
        createdAt="2026-03-29T09:00:00Z",
        summary="Completed purchase and handover",
    ),
    OrderRecord(
        orderId="ORD-2004",
        customerId="CUST-1001",
        carId="CAR-1003",
        status="pending",
        createdAt="2026-05-01T16:20:00Z",
        summary="Awaiting service approval",
    ),
]


CUSTOMERS = [
    CustomerRecord(
        customerId="CUST-1001",
        firstName="John",
        lastName="Smith",
        email="john.smith@example.com",
        phone="+447700900123",
        orderCount=2,
    ),
    CustomerRecord(
        customerId="CUST-1002",
        firstName="Sarah",
        lastName="Patel",
        email="sarah.patel@example.com",
        phone="+447700900223",
        orderCount=1,
    ),
    CustomerRecord(
        customerId="CUST-1003",
        firstName="Alex",
        lastName="Morgan",
        email="alex.morgan@example.com",
        phone="+447700900323",
        orderCount=1,
    ),
]
