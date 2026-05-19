# Mock Customer Database API

Tiny FastAPI mock backend for testing customer, car, and order lookups against hardcoded data.

## Public endpoints

- `GET /cars`
- `GET /customers`
- `GET /orders`

All endpoints return list-shaped JSON responses:

```json
{
  "items": [],
  "count": 0
}
```

## Query behavior

### `/cars`

Supports optional query params:

- `carId`
- `make`
- `model`
- `year`
- `status`

### `/customers`

Supports optional query params:

- `customerId`
- `email`
- `phone`
- `name`

### `/orders`

Supports optional query params:

- `orderId`
- `customerId`
- `status`

This covers:

- listing all orders for a customer
- checking a single order
- checking order status

## Run locally

```bash
.venv/bin/python -m uvicorn app.main:app --reload
```

## Test

```bash
.venv/bin/python -m unittest discover -s tests -v
```
