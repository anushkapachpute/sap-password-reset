import json

from app.audit.service import (
    AUDIT_FILE,
    write_audit_event,
)


def test_audit_event_is_written(tmp_path, monkeypatch):
    audit_file = tmp_path / "audit.log"

    monkeypatch.setattr(
        "app.audit.service.AUDIT_FILE",
        audit_file,
    )

    write_audit_event(
        event_type="PASSWORD_RESET",
        employee_id="U1001",
        status="SUCCESS",
        details="Password reset completed",
    )

    assert audit_file.exists()

    line = audit_file.read_text(encoding="utf-8").strip()

    event = json.loads(line)

    assert event["event_type"] == "PASSWORD_RESET"
    assert event["employee_id"] == "U1001"
    assert event["status"] == "SUCCESS"
    assert event["details"] == "Password reset completed"