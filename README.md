# Calas Agent API Mock

Mock FastAPI implementation for testing broker-agent tool workflows around vehicle discovery, pricing, quotes, and reservations.

## Authorization

Use a bearer token in the `Authorization` header.

Valid mock token:

```text
broker-agent-valid-token-2026
```

Disabled mock token for testing `403`:

```text
broker-agent-disabled-token-2026
```

## Public endpoints

- `GET /api/agent/broker/vehicles`
- `GET /api/agent/broker/vehicles/{id}`
- `GET /api/agent/broker/vehicles/{id}/prices`
- `POST /api/agent/broker/quotes`
- `GET /api/agent/broker/quotes/{id}`
- `POST /api/agent/broker/vehicles/{id}/reserve`

## Useful mock behaviors

- vehicle `123`: details and colors retrieved
- vehicle `124`: details pending and colors pending
- vehicle `125`: details failed and colors retrieved
- vehicles `125` and `128`: reservation conflict
- quote ids `Q-1001` to `Q-1004`: seeded quote records

## Example requests

List vehicles:

```bash
curl \
  -H "Authorization: Bearer broker-agent-valid-token-2026" \
  "http://localhost:8000/api/agent/broker/vehicles?make=Tesla&is_featured=true&page=1&per_page=5"
```

Get a vehicle:

```bash
curl \
  -H "Authorization: Bearer broker-agent-valid-token-2026" \
  "http://localhost:8000/api/agent/broker/vehicles/123?tax_band_reference=salary-sacrifice-band-one&maintenance_included=true"
```

Get prices only:

```bash
curl \
  -H "Authorization: Bearer broker-agent-valid-token-2026" \
  "http://localhost:8000/api/agent/broker/vehicles/126/prices?tax_band_reference=salary-sacrifice-band-two&maintenance_included=false"
```

Create a quote:

```bash
curl \
  -X POST \
  -H "Authorization: Bearer broker-agent-valid-token-2026" \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_specification_id": 127,
    "term_in_months": 48,
    "annual_mileage": 10000,
    "tax_band_reference": "salary-sacrifice-band-one",
    "maintenance_included": true,
    "customer_reference": "CUST-ECHO"
  }' \
  "http://localhost:8000/api/agent/broker/quotes"
```

Reserve a vehicle:

```bash
curl \
  -X POST \
  -H "Authorization: Bearer broker-agent-valid-token-2026" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_reference": "CUST-ZETA",
    "reservation_note": "Urgent customer."
  }' \
  "http://localhost:8000/api/agent/broker/vehicles/126/reserve"
```

## Docs

- `/docs`
- `/redoc`
- `/openapi.json`
- `/openapi.yaml`

## Run locally

```bash
.venv/bin/python -m uvicorn app.main:app --reload
```

## Test

```bash
.venv/bin/python -m unittest discover -s tests -v
```
