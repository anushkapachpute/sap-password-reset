from app.database.db import get_connection, initialize_database


USERS = [
    (
        "U1001",
        "john.smith",
        "john@example.com",
        "John Smith",
        "ACTIVE",
        "USER",
    ),
    (
        "U1002",
        "jane.doe",
        "jane@example.com",
        "Jane Doe",
        "ACTIVE",
        "USER",
    ),
    (
        "U1003",
        "disabled.user",
        "disabled@example.com",
        "Disabled User",
        "INACTIVE",
        "USER",
    ),
]


def seed_users() -> None:
    initialize_database()

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT OR IGNORE INTO users (
                employee_id,
                username,
                email,
                full_name,
                status,
                role
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            USERS,
        )


if __name__ == "__main__":
    seed_users()
    print("Database seeded successfully.")