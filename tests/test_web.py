from unittest.mock import patch

from fastapi.testclient import TestClient

from app.web import app


client = TestClient(app)


@patch("app.web.reset_password")
def test_chat_resets_employee_id(mock_reset):
    mock_reset.return_value = {
        "success": True,
        "employee_id": "U1001",
        "username": "john.smith",
        "email": "john@example.com",
        "temporary_password": "Temp@Test123",
    }

    response = client.post("/api/chat", json={"employee_id": " u1001 "})

    assert response.status_code == 200
    assert response.json()["success"] is True
    mock_reset.assert_called_once_with("U1001")


def test_index_serves_chatbot():
    response = client.get("/")

    assert response.status_code == 200
    assert "SAP Access Desk" in response.text


def test_chat_rejects_empty_employee_id():
    response = client.post("/api/chat", json={"employee_id": " "})

    assert response.status_code == 422
