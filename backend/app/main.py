"""PolicyLens FastAPI application entry point."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import contradictions, documents
from app.core.config import get_settings
from app.core.database import init_db
from app.core.logging_config import setup_logging

settings = get_settings()
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup, clean up on shutdown."""
    logger.info("Starting PolicyLens API...")
    init_db()
    logger.info("Database initialized.")
    yield
    logger.info("Shutting down PolicyLens API.")


app = FastAPI(
    title="PolicyLens API",
    description="Policy document contradiction detection system",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}


app.include_router(documents.router, prefix="/api/v1")
app.include_router(contradictions.router, prefix="/api/v1")
