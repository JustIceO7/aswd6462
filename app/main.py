from fastapi import FastAPI
from .config import settings
from contextlib import asynccontextmanager
import logging
from fastapi.middleware.cors import CORSMiddleware

from .api.router import router

# Configure logging
logging.basicConfig(
    level=settings.LOG_LEVEL.upper(),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for application startup and shutdown.

    Handles startup tasks and cleaning up after application closes.

    """
    logger.info("=" * 60)
    logger.info("Application - Start Up")
    logger.info("=" * 60)

    try:
        from .db.session import get_engine, create_tables
        from .scripts.ingestion import run_ingestion

        logger.info("Setting up schema...")
        create_tables()
        logger.info("Schema ready")

        logger.info("Loading movie data...")
        run_ingestion()
        logger.info("Movie data available")
    except Exception:
        logger.exception("Database setup failed")
        raise

    logger.info("=" * 60)
    logger.info("Application - Setup Complete")
    logger.info("=" * 60)
    yield

    logger.info("=" * 60)
    logger.info("Application - Shutting down")
    logger.info("=" * 60)

    logger.info("Initializing Cleanup")
    get_engine().dispose()
    logger.info("Database connections closed")

    logger.info("=" * 60)
    logger.info("Application - Shutdown Complete")
    logger.info("=" * 60)

app = FastAPI(
    title="Movie Agent API",
    description="A conversational movie assistant that uses structured movie data and an LLM to answer user queries.",
    version="1.0.0",
    lifespan=lifespan
    )

app.include_router(
    router,
    prefix="/api",
)

# Allows all origins for now
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    """
    Health check.

    Returns ok status to verify that the application is running.
    """
    return {"status": "ok"}