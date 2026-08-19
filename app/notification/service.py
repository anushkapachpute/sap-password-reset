from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
NOTIFICATION_FILE = BASE_DIR / "data" / "notifications.txt"


def send_password_reset_notification(
    employee_id: str,
    username: str,
    email: str,
    temporary_password: str,
) -> None:
    NOTIFICATION_FILE.parent.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).isoformat()

    message = (
        f"[{timestamp}]\n"
        f"Password reset notification\n"
        f"Employee ID: {employee_id}\n"
        f"Username: {username}\n"
        f"Email: {email}\n"
        f"Temporary Password: {temporary_password}\n"
        f"{'-' * 60}\n"
    )

    with NOTIFICATION_FILE.open("a", encoding="utf-8") as file:
        file.write(message)