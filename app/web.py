from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.services.password_reset import reset_password


BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"

app = FastAPI(
    title="SAP Access Desk",
    description="Chat interface for the local SAP password reset workflow",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


class ChatRequest(BaseModel):
    employee_id: str = Field(min_length=1, max_length=32)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "sap-access-desk"}


@app.post("/api/chat")
def chat(request: ChatRequest):
    employee_id = request.employee_id.strip().upper()
    if not employee_id:
        raise HTTPException(status_code=422, detail="Employee ID cannot be empty.")

    return reset_password(employee_id)
