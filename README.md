# Minimal Vapi Operations API

Tiny FastAPI prototype for testing whether a Vapi agent can:

- call `POST /discover-operations`
- read returned operation definitions
- call `POST /run-operation` with the right `operationKey` and `input`

## Endpoints

- `POST /discover-operations`
- `POST /run-operation`

Both endpoints accept arbitrary JSON payloads, print the full request payload to stdout, and write the payload to timestamped JSON files under `logs/`.

`/run-operation` supports both:

- a flattened payload with top-level `operationKey` and `input`
- a raw Vapi webhook payload with nested `message.toolCallList[].function.arguments`

When the incoming request is a real Vapi tool-call payload, the API responds using Vapi’s required custom tool shape:

```json
{
  "results": [
    {
      "toolCallId": "call_123",
      "result": {
        "success": true,
        "operationKey": "orders.list",
        "result": {
          "items": [],
          "count": 0
        }
      }
    }
  ]
}
```

Notes:

- `toolCallId` matches the incoming Vapi tool call ID exactly
- `result` is returned as a structured JSON object
- per Vapi guidance, tool-call errors are returned inside the `results` array rather than as non-200 responses

## Run locally

`uvicorn` is not currently installed in this virtualenv, so install it first if you want to run the API server:

```bash
.venv/bin/pip install uvicorn
.venv/bin/python -m uvicorn app.main:app --reload
```

## Test

```bash
.venv/bin/python -m unittest discover -s tests -v
```
