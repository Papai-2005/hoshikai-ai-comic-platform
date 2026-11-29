from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import settings
import logging

from app.api.v1.endpoints import stories

from app.core.logging_config import setup_logging

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered comic and manga creation platform.",
    version=settings.APP_VERSION,
)

setup_logging()

logger = logging.getLogger("hoshikai")
logger.info("HOSHIKAI API is starting...")


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to HOSHIKAI API!",
        "status": "running",
        "version": settings.APP_VERSION,
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "HOSHIKAI API",
    }


app.include_router(
    stories.router,
    prefix="/api/v1/stories",
    tags=["Stories"],
)

app.include_router(
    api_router,
    prefix="/api/v1",
)
