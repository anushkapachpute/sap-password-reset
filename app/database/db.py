import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "sap_poc.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database() -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    with get_connection() as connection:
        connection.executescript(schema)


def get_user_by_employee_id(employee_id: str):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT
                id,
                employee_id,
                username,
                email,
                full_name,
                status,
                role
            FROM users
            WHERE employee_id = ?
            """,
            (employee_id,),
        )

        return cursor.fetchone()