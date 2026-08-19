from fastapi.testclient import TestClient

from app.config import SAP_ADMIN_PASSWORD, SAP_ADMIN_USERNAME
from app.sap.mock_sap import app


client = TestClient(app)


VALID_HEADERS = {
    "X-Admin-Username": SAP_ADMIN_USERNAME,
    "X-Admin-Password": SAP_ADMIN_PASSWORD,
}


INVALID_HEADERS = {
    "X-Admin-Username": "wrong_admin",
    "X-Admin-Password": "wrong_password",
}


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_valid_admin_can_get_user():
    response = client.get(
        "/users/U1001",
        headers=VALID_HEADERS,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["employee_id"] == "U1001"
    assert data["status"] == "ACTIVE"


def test_invalid_admin_is_rejected():
    response = client.get(
        "/users/U1001",
        headers=INVALID_HEADERS,
    )

    assert response.status_code == 401


def test_unknown_user_returns_404():
    response = client.get(
        "/users/U9999",
        headers=VALID_HEADERS,
    )

    assert response.status_code == 404


def test_inactive_user_cannot_reset_password():
    response = client.post(
        "/users/U1003/reset-password",
        headers=VALID_HEADERS,
    )

    assert response.status_code == 400


def test_active_user_password_reset_succeeds():
    response = client.post(
        "/users/U1001/reset-password",
        headers=VALID_HEADERS,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["employee_id"] == "U1001"
    assert data["status"] == "PASSWORD_RESET"
    assert data["temporary_password"]