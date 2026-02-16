from __future__ import annotations

from fastapi import APIRouter, Depends
from app_fortune_telling.core.config import Settings, get_settings
from app_fortune_telling.api.v1.schemas.fortune import FortuneRequest, FortuneResponse
from app_fortune_telling.services.fortune.service import run_fortune

router = APIRouter(prefix="/fortune", tags=["fortune"])


@router.post("/run", response_model=FortuneResponse)
def fortune_run(req: FortuneRequest, settings: Settings = Depends(get_settings)) -> FortuneResponse:
    out = run_fortune(settings=settings, req_dict=req.model_dump())
    return FortuneResponse(**out)
