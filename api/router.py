from __future__ import annotations

from fastapi import APIRouter
from app_fortune_telling.api.v1.endpoints.health import router as health_router
from app_fortune_telling.api.v1.endpoints.fortune import router as fortune_router

router = APIRouter()
router.include_router(health_router)
router.include_router(fortune_router)
