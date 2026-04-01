from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app.core.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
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


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Returns the live status of the API and its database connection.
    Always returns HTTP 200; inspect the 'db' field for connection health.
    """
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_status = "connected"
    except OperationalError:
        db_status = "error"

    return {"status": "ok", "db": db_status}
