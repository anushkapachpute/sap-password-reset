from secrets import token_urlsafe

from fastapi import FastAPI, Header, HTTPException

from app.config import SAP_ADMIN_PASSWORD, SAP_ADMIN_USERNAME
from app.database.db import get_user_by_employee_id


app = FastAPI(
    title="Mock SAP Service",
    description="Local mock SAP service for the password reset POC",
    version="1.0.0",
)


# Simulated password state inside the Mock SAP system.
# This is intentionally kept separate from the user directory.
password_store: dict[str, str] = {}


def authenticate_admin(username: str | None, password: str | None) -> bool:
    return (
        username == SAP_ADMIN_USERNAME
        and password == SAP_ADMIN_PASSWORD
    )


def generate_temporary_password() -> str:
    return f"Temp@{token_urlsafe(8)}"


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "mock-sap",
    }


@app.get("/users/{employee_id}")
def get_sap_user(
    employee_id: str,
    x_admin_username: str | None = Header(default=None),
    x_admin_password: str | None = Header(default=None),
):
    if not authenticate_admin(x_admin_username, x_admin_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid SAP admin credentials",
        )

    user = get_user_by_employee_id(employee_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="SAP user not found",
        )

    return {
        "employee_id": user["employee_id"],
        "username": user["username"],
        "email": user["email"],
        "full_name": user["full_name"],
        "status": user["status"],
    }


@app.post("/users/{employee_id}/reset-password")
def reset_password(
    employee_id: str,
    x_admin_username: str | None = Header(default=None),
    x_admin_password: str | None = Header(default=None),
):
    if not authenticate_admin(x_admin_username, x_admin_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid SAP admin credentials",
        )

    user = get_user_by_employee_id(employee_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="SAP user not found",
        )

    if user["status"] != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="SAP user is inactive",
        )

    temporary_password = generate_temporary_password()

    password_store[employee_id] = temporary_password

    return {
        "employee_id": employee_id,
        "username": user["username"],
        "status": "PASSWORD_RESET",
        "temporary_password": temporary_password,
    }