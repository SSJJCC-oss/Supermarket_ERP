from pathlib import Path

import httpx
from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.llm import ask_llm

app = FastAPI(title="Supermarket ERP", version="0.2.0")


@app.exception_handler(PermissionError)
def handle_permission_error(request: Request, exc: PermissionError):
    return JSONResponse(status_code=403, content={"detail": str(exc)})


@app.exception_handler(ValueError)
def handle_value_error(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}

STATIC_DIR = Path(__file__).parent / "static"


class ChatIn(BaseModel):
    message: str
    history: list[dict] = []


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/assistant/chat")
async def chat(body: ChatIn):
    try:
        reply = await ask_llm(body.message, body.history[-10:])
    except (httpx.HTTPError, RuntimeError) as e:
        return JSONResponse(status_code=503,
                            content={"detail": f"Local LLM unavailable: {e}"})
    return {"reply": reply, "model": settings.local_llm_model}