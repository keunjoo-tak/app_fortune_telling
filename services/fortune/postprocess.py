from __future__ import annotations

import json
from typing import Any, Dict


def ensure_json_object(text: str) -> Dict[str, Any]:
    """
    모델이 JSON 외 텍스트를 섞는 경우를 대비한 최소 파서.
    - 가장 바깥 { ... }를 추출해 JSON으로 파싱 시도
    """
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        return json.loads(text)

    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        candidate = text[start : end + 1]
        return json.loads(candidate)

    raise ValueError("Model output is not a JSON object.")
