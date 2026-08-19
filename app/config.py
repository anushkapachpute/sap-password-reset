import os

from dotenv import load_dotenv

load_dotenv()

SAP_ADMIN_USERNAME = os.getenv("SAP_ADMIN_USERNAME")
SAP_ADMIN_PASSWORD = os.getenv("SAP_ADMIN_PASSWORD")
SAP_BASE_URL = os.getenv("SAP_BASE_URL", "http://127.0.0.1:8000")


if not SAP_ADMIN_USERNAME or not SAP_ADMIN_PASSWORD:
    raise RuntimeError(
        "SAP_ADMIN_USERNAME and SAP_ADMIN_PASSWORD must be configured."
    )