from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4


LOGS_DIR = Path(__file__).resolve().parent.parent / "logs"


def log_payload(endpoint_name: str, payload: dict) -> Path:
    endpoint_dir = LOGS_DIR / endpoint_name
    endpoint_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    destination = endpoint_dir / f"{timestamp}-{uuid4().hex}.json"
    serialized = json.dumps(payload, indent=2, sort_keys=True)

    print(f"[{endpoint_name}] Received payload:")
    print(serialized)

    destination.write_text(serialized + "\n", encoding="utf-8")
    return destination
