import json
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
AUDIT_FILE = BASE_DIR / "data" / "audit.log"


def write_audit_event(
    event_type: str,
    employee_id: str,
    status: str,
    details: str = "",
) -> None:
    AUDIT_FILE.parent.mkdir(parents=True, exist_ok=True)

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "employee_id": employee_id,
        "status": status,
        "details": details,
    }

    with AUDIT_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")