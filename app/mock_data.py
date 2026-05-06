from app.schemas import OperationDefinition, OrderDetail


OPERATIONS = [
    OperationDefinition(
        key="orders.list",
        title="List orders",
        description="Search orders by customer details",
        inputSchema={
            "type": "object",
            "properties": {
                "customerName": {"type": "string"},
                "email": {"type": "string"},
                "phone": {"type": "string"},
            },
        },
    ),
    OperationDefinition(
        key="orders.get",
        title="Get order",
        description="Get full details of a single order by order ID",
        inputSchema={
            "type": "object",
            "properties": {"orderId": {"type": "string"}},
            "required": ["orderId"],
        },
    ),
]


ORDER_DETAILS = {
    "ORD-1001": OrderDetail(
        orderId="ORD-1001",
        customerName="John Smith",
        email="john@example.com",
        phone="+447700900123",
        status="shipped",
        items=[{"name": "Running Shoes", "quantity": 1, "price": 79.99}],
        total=79.99,
    ),
    "ORD-1002": OrderDetail(
        orderId="ORD-1002",
        customerName="Jane Doe",
        email="jane@example.com",
        phone="+447700900456",
        status="processing",
        items=[{"name": "Trail Jacket", "quantity": 1, "price": 129.0}],
        total=129.0,
    ),
}
