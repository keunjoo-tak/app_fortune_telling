from __future__ import annotations

import uuid
import logging
from typing import Any, Dict

from app_fortune_telling.clients.gemini import GeminiClientProvider
from app_fortune_telling.core.config import Settings
from app_fortune_telling.utils.calendar import normalize_birth_date
from app_fortune_telling.utils.timeparse import parse_time_range
from app_fortune_telling.utils.storage import append_jsonl, append_sqlite_run
from app_fortune_telling.services.fortune.prompts import base_system_prompt, question_prompt, build_user_prompt
from app_fortune_telling.services.fortune.postprocess import ensure_json_object

from fastapi import HTTPException
from google.genai.errors import ClientError

logger = logging.getLogger(__name__)


def run_fortune(
    settings: Settings,
    req_dict: Dict[str, Any],
) -> Dict[str, Any]:
    request_id = str(uuid.uuid4())

    # 1) Normalize (calendar + time range)
    normalized_birth = normalize_birth_date(
        d=req_dict["birth_date"],
        calendar=req_dict["calendar_type"],
        is_leap_month=req_dict.get("is_leap_month", False),
    )
    tr = parse_time_range(req_dict.get("birth_time_range"))

    normalized = {
        "input_calendar": normalized_birth.input_calendar,
        "input_date": str(normalized_birth.input_date),
        "solar_date": str(normalized_birth.solar_date),
        "lunar_date": str(normalized_birth.lunar_date),
        "is_leap_month": normalized_birth.is_leap_month,
        "birth_time_range": {
            "raw": req_dict.get("birth_time_range"),
            "start": tr.start.isoformat(timespec="minutes") if tr.start else None,
            "end": tr.end.isoformat(timespec="minutes") if tr.end else None,
        },
    }

    # 2) Build prompt
    qdesc = question_prompt(req_dict["question_type"])
    payload_for_prompt = {
        **req_dict,
        "question_type_desc": qdesc,
        "normalized": normalized,
    }

    system = base_system_prompt(req_dict.get("tone_strength", 50))
    user = build_user_prompt(payload_for_prompt)

    # 3) Call model
    client = GeminiClientProvider.get_client("fortune")
    model_name = settings.gemini_model_name

    combined_prompt = f"""[SYSTEM]
    {system}

    [USER]
    {user}
    """
    # google-genai (Vertex) 호출
    # client.models.generate_content(model=..., contents=[...]) 형태 사용
    try:
        resp = client.models.generate_content(
            model=model_name,
            contents=combined_prompt,  # Vertex 호환 방식
        )
        raw_text = resp.text or ""

    except ClientError as e:
        logger.exception("Gemini API ClientError")
        raise HTTPException(
            status_code=502,
            detail={
                "error": "GEMINI_API_ERROR",
                "message": "Gemini API 요청 처리 중 오류가 발생했습니다.",
                "provider": "gemini",
                "model": model_name,
            },
        )

    except Exception as e:
        logger.exception("Unexpected error during Gemini call")
        raise HTTPException(
            status_code=502,
            detail={
                "error": "UPSTREAM_MODEL_ERROR",
                "message": "외부 모델 호출 중 예기치 못한 오류가 발생했습니다.",
                "provider": "gemini",
                "model": model_name,
            },
        )


    # 4) Postprocess JSON
    result_obj = ensure_json_object(raw_text)

    # 5) Persist (request + response)
    record_payload = {
        "request_id": request_id,
        "request": req_dict,
        "normalized": normalized,
        "model": model_name,
        "raw_text": raw_text,
        "result": result_obj,
    }

    if settings.store_jsonl:
        try:
            append_jsonl(
                settings.log_dir,
                "fortune_requests.jsonl",
                record_payload,
            )
        except Exception:
            logger.exception("Failed to persist jsonl log (ignored)")

    if settings.store_db:
        try:
            append_sqlite_run(settings.db_path, record_payload)
        except Exception:
            logger.exception("Failed to persist sqlite record (ignored)")

    return {
        "request_id": request_id,
        "model": model_name,
        "normalized": normalized,
        "result": result_obj,
        "raw_text": raw_text,
    }
