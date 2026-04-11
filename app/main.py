from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
from sqlalchemy import text

from app.auth.routes.v1.auth_routes import router as auth_router
from app.clients.routes.v1.clients_routes import router as clients_router
from app.core.database import engine
from app.firms.routes.v1.firms_routes import router as firms_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> Any:
    # Startup: nothing blocking needed; engine is lazy
    yield
    # Shutdown: dispose connection pool cleanly
    await engine.dispose()


app = FastAPI(
    title="GST Reconciliation API",
    description="Automated GST GSTR-2B vs Purchase Register reconciliation for Chartered Accountants",
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> Any:
    """
    Global interceptor for all unhandled catastrophic traces.
    Ensures exceptions propagating from services strictly log full tracebacks
    across all files back to the gateway.
    """
    logger.exception(f"Unhandled system fault crashing at route {request.url.path}")
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})


# ── Middleware ───────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev. In production, load from settings.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────────────────────────────────────
app.include_router(auth_router, prefix="/api/v1")
app.include_router(clients_router, prefix="/api/v1")
app.include_router(firms_router, prefix="/api/v1")


# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health_check() -> Any:
    """
    Returns the live status of the API and its database connection.
    Always returns HTTP 200; inspect the 'db' field for connection health.
    """
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception:
        db_status = "error"

    return {"status": "ok", "db": db_status}
