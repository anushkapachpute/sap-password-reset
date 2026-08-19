from app.notification.service import (
    NOTIFICATION_FILE,
    send_password_reset_notification,
)


def test_password_reset_notification_is_written(tmp_path, monkeypatch):
    notification_file = tmp_path / "notifications.txt"

    monkeypatch.setattr(
        "app.notification.service.NOTIFICATION_FILE",
        notification_file,
    )

    send_password_reset_notification(
        employee_id="U1001",
        username="john.smith",
        email="john@example.com",
        temporary_password="Temp@Test123",
    )

    assert notification_file.exists()

    content = notification_file.read_text(encoding="utf-8")

    assert "U1001" in content
    assert "john.smith" in content
    assert "john@example.com" in content
    assert "Temp@Test123" in content