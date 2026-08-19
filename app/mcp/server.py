# from fastmcp import FastMCP

# from app.database.db import get_user_by_employee_id

# import httpx

# from app.config import (
#     SAP_ADMIN_PASSWORD,
#     SAP_ADMIN_USERNAME,
#     SAP_BASE_URL,
# )


# mcp = FastMCP("SAP Password Reset POC")


# @mcp.tool()
# def check_user(employee_id: str) -> dict:
#     """
#     Check whether an SAP user exists in the local user directory.
#     """

#     user = get_user_by_employee_id(employee_id)

#     if user is None:
#         return {
#             "found": False,
#             "employee_id": employee_id,
#         }

#     return {
#         "found": True,
#         "employee_id": user["employee_id"],
#         "username": user["username"],
#         "email": user["email"],
#         "full_name": user["full_name"],
#         "status": user["status"],
#         "role": user["role"],
#     }


# @mcp.tool()
# def validate_user(employee_id: str) -> dict:
#     """
#     Validate whether an SAP user is eligible for password reset.
#     """

#     user = get_user_by_employee_id(employee_id)

#     if user is None:
#         return {
#             "valid": False,
#             "employee_id": employee_id,
#             "reason": "USER_NOT_FOUND",
#         }

#     if user["status"] != "ACTIVE":
#         return {
#             "valid": False,
#             "employee_id": employee_id,
#             "reason": "USER_NOT_ACTIVE",
#         }

#     return {
#         "valid": True,
#         "employee_id": employee_id,
#         "reason": "USER_ELIGIBLE",
#     }



# @mcp.tool()
# def reset_sap_password(employee_id: str) -> dict:
#     """
#     Reset an SAP user's password using the privileged Mock SAP service.
#     """

#     headers = {
#         "X-Admin-Username": SAP_ADMIN_USERNAME,
#         "X-Admin-Password": SAP_ADMIN_PASSWORD,
#     }

#     try:
#         response = httpx.post(
#             f"{SAP_BASE_URL}/users/{employee_id}/reset-password",
#             headers=headers,
#             timeout=5.0,
#         )

#         if response.status_code == 200:
#             data = response.json()

#             return {
#                 "success": True,
#                 "employee_id": data["employee_id"],
#                 "username": data["username"],
#                 "temporary_password": data["temporary_password"],
#             }

#         return {
#             "success": False,
#             "employee_id": employee_id,
#             "status_code": response.status_code,
#             "error": response.json().get(
#                 "detail",
#                 "Password reset failed",
#             ),
#         }

#     except httpx.RequestError as exc:
#         return {
#             "success": False,
#             "employee_id": employee_id,
#             "error": f"Mock SAP unavailable: {exc}",
#         }

# if __name__ == "__main__":
#     mcp.run()





from mcp.server.fastmcp import FastMCP

from app.database.db import get_user_by_employee_id
from app.services.password_reset import reset_password


mcp = FastMCP("SAP Password Reset POC")


@mcp.tool()
def check_user(employee_id: str) -> dict:
    """
    Check whether an SAP user exists in the local user directory.
    """

    user = get_user_by_employee_id(employee_id)

    if user is None:
        return {
            "found": False,
            "employee_id": employee_id,
        }

    return {
        "found": True,
        "employee_id": user["employee_id"],
        "username": user["username"],
        "email": user["email"],
        "full_name": user["full_name"],
        "status": user["status"],
        "role": user["role"],
    }


@mcp.tool()
def validate_user(employee_id: str) -> dict:
    """
    Validate whether an SAP user is eligible for password reset.
    """

    user = get_user_by_employee_id(employee_id)

    if user is None:
        return {
            "valid": False,
            "employee_id": employee_id,
            "reason": "USER_NOT_FOUND",
        }

    if user["status"] != "ACTIVE":
        return {
            "valid": False,
            "employee_id": employee_id,
            "reason": "USER_NOT_ACTIVE",
        }

    return {
        "valid": True,
        "employee_id": employee_id,
        "reason": "USER_ELIGIBLE",
    }


@mcp.tool()
def reset_sap_password(employee_id: str) -> dict:
    """
    Execute the complete SAP password-reset workflow.
    """

    return reset_password(employee_id)


if __name__ == "__main__":
    mcp.run()