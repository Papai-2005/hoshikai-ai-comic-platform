from fastapi import APIRouter

from app.api.v1.endpoints import (
    comics,
    health,
    generated_comics,
)

api_router = APIRouter()

api_router.include_router(
    health.router,
    prefix="/health",
)

api_router.include_router(
    comics.router,
    prefix="/comics",
)

api_router.include_router(
    generated_comics.router,
    prefix="/generated-chapters",
    tags=["Generated Chapters"],
)

