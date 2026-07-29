"""FastAPI application entry point for the Freshline backend."""

from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.dashboard import router as dashboard_router
from src.db.db_connection import close_pool
from src.twilio.webhook import router as twilio_router


def _cors_origins() -> list[str]:
    """Local dashboard + optional comma-separated CORS_ORIGINS env."""
    origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    extra = os.getenv("CORS_ORIGINS", "")
    for part in extra.split(","):
        origin = part.strip().rstrip("/")
        if origin and origin not in origins:
            origins.append(origin)
    return origins


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    close_pool()


app = FastAPI(title="Freshline WhatsApp AI Ordering System", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(twilio_router)
app.include_router(dashboard_router)


@app.get("/health")
def health():
    return {"status": "ok"}
