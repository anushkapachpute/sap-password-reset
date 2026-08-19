from app.database.db import (
    get_user_by_employee_id,
    initialize_database,
)


def test_database_initializes():
    initialize_database()


def test_existing_user_can_be_found():
    user = get_user_by_employee_id("U1001")

    assert user is not None
    assert user["employee_id"] == "U1001"
    assert user["username"] == "john.smith"
    assert user["status"] == "ACTIVE"


def test_unknown_user_returns_none():
    user = get_user_by_employee_id("U9999")

    assert user is None


def test_inactive_user_can_be_identified():
    user = get_user_by_employee_id("U1003")

    assert user is not None
    assert user["status"] == "INACTIVE"