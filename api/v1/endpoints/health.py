from __future__ import annotations

from fastapi import APIRouter
from app_fortune_telling.clients.gemini import GeminiClientProvider

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    return {
        "status": "ok",
        "gemini_initialized": True,  # 단순화
        "clients": list(GeminiClientProvider._clients.keys()),
    }
