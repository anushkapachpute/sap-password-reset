import httpx

from app.audit.service import write_audit_event
from app.config import (
    SAP_ADMIN_PASSWORD,
    SAP_ADMIN_USERNAME,
    SAP_BASE_URL,
)
from app.database.db import get_user_by_employee_id
from app.notification.service import send_password_reset_notification


def reset_password(employee_id: str) -> dict:
    """
    Execute the complete SAP password-reset workflow.

    Steps:
    1. Find the user.
    2. Validate that the user is active.
    3. Call Mock SAP using privileged credentials.
    4. Send/write notification.
    5. Write audit event.
    6. Return the workflow result.
    """

    # ---------------------------------------------------------
    # Step 1: Find user
    # ---------------------------------------------------------

    user = get_user_by_employee_id(employee_id)

    if user is None:
        write_audit_event(
            event_type="PASSWORD_RESET",
            employee_id=employee_id,
            status="REJECTED",
            details="User not found",
        )

        return {
            "success": False,
            "employee_id": employee_id,
            "reason": "USER_NOT_FOUND",
        }

    # ---------------------------------------------------------
    # Step 2: Validate user
    # ---------------------------------------------------------

    if user["status"] != "ACTIVE":
        write_audit_event(
            event_type="PASSWORD_RESET",
            employee_id=employee_id,
            status="REJECTED",
            details="User is inactive",
        )

        return {
            "success": False,
            "employee_id": employee_id,
            "username": user["username"],
            "reason": "USER_NOT_ACTIVE",
        }

    # ---------------------------------------------------------
    # Step 3: Call Mock SAP
    # ---------------------------------------------------------

    headers = {
        "X-Admin-Username": SAP_ADMIN_USERNAME,
        "X-Admin-Password": SAP_ADMIN_PASSWORD,
    }

    try:
        response = httpx.post(
            f"{SAP_BASE_URL}/users/{employee_id}/reset-password",
            headers=headers,
            timeout=5.0,
        )

    except httpx.RequestError as exc:

        write_audit_event(
            event_type="PASSWORD_RESET",
            employee_id=employee_id,
            status="FAILED",
            details=f"Mock SAP unavailable: {exc}",
        )

        return {
            "success": False,
            "employee_id": employee_id,
            "username": user["username"],
            "reason": "SAP_UNAVAILABLE",
        }

    # ---------------------------------------------------------
    # Step 4: Handle SAP failure
    # ---------------------------------------------------------

    if response.status_code != 200:

        try:
            detail = response.json().get(
                "detail",
                "SAP password reset failed",
            )
        except ValueError:
            detail = "SAP password reset failed"

        write_audit_event(
            event_type="PASSWORD_RESET",
            employee_id=employee_id,
            status="FAILED",
            details=detail,
        )

        return {
            "success": False,
            "employee_id": employee_id,
            "username": user["username"],
            "reason": "SAP_RESET_FAILED",
            "detail": detail,
        }

    # ---------------------------------------------------------
    # Step 5: Extract SAP result
    # ---------------------------------------------------------

    data = response.json()

    temporary_password = data["temporary_password"]

    # ---------------------------------------------------------
    # Step 6: Write notification
    # ---------------------------------------------------------

    send_password_reset_notification(
        employee_id=employee_id,
        username=user["username"],
        email=user["email"],
        temporary_password=temporary_password,
    )

    # ---------------------------------------------------------
    # Step 7: Audit successful reset
    # ---------------------------------------------------------

    write_audit_event(
        event_type="PASSWORD_RESET",
        employee_id=employee_id,
        status="SUCCESS",
        details="Password reset completed successfully",
    )

    # ---------------------------------------------------------
    # Step 8: Return result
    # ---------------------------------------------------------

    return {
        "success": True,
        "employee_id": employee_id,
        "username": user["username"],
        "email": user["email"],
        "temporary_password": temporary_password,
        "reason": "PASSWORD_RESET_SUCCESSFUL",
    }