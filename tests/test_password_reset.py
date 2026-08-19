from unittest.mock import Mock, patch

from app.services.password_reset import reset_password


def test_unknown_user_is_rejected():
    result = reset_password("U9999")

    assert result["success"] is False
    assert result["reason"] == "USER_NOT_FOUND"


def test_inactive_user_is_rejected():
    result = reset_password("U1003")

    result = reset_password("U1003")

    assert result["success"] is False
    assert result["reason"] == "USER_NOT_ACTIVE"


@patch("app.services.password_reset.send_password_reset_notification")
@patch("app.services.password_reset.write_audit_event")
@patch("app.services.password_reset.httpx.post")
def test_active_user_reset_succeeds(
    mock_post,
    mock_audit,
    mock_notification,
):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "employee_id": "U1001",
        "username": "john.smith",
        "status": "PASSWORD_RESET",
        "temporary_password": "Temp@Test123",
    }

    mock_post.return_value = mock_response

    result = reset_password("U1001")

    assert result["success"] is True
    assert result["employee_id"] == "U1001"
    assert result["username"] == "john.smith"
    assert result["temporary_password"] == "Temp@Test123"

    mock_post.assert_called_once()
    mock_notification.assert_called_once()
    mock_audit.assert_called_once()