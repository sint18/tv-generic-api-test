# Calas Agent API Mock

Mock FastAPI implementation aligned to the provided Calas Agent API broker vehicle spec.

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

## Public endpoint

- `GET /api/agent/broker/vehicles/{id}`

Query params:

- `tax_band_reference` required, for example `salary-sacrifice-band-one`
- `maintenance_included` optional, defaults to `true`

Mock vehicle variants:

- `123` details and colors retrieved
- `124` details pending and colors pending
- `125` details failed and colors retrieved

Unknown IDs return:

```json
{
  "message": "No query results."
}
```

Example:

```bash
curl \
  -H "Authorization: Bearer broker-agent-valid-token-2026" \
  "http://localhost:8000/api/agent/broker/vehicles/123?tax_band_reference=salary-sacrifice-band-one&maintenance_included=true"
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
