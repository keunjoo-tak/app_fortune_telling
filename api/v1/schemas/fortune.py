from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field


QuestionType = Literal["basic", "money", "health", "love", "career", "relationship"]
CalendarType = Literal["solar", "lunar"]


class FortuneRequest(BaseModel):
    name_kr: str = Field(..., description="한글 이름")
    name_hanja: Optional[str] = Field(None, description="한자 이름(옵션)")
    birth_date: date = Field(..., description="생년월일 (YYYY-MM-DD)")
    calendar_type: CalendarType = Field(..., description="solar|lunar")
    is_leap_month: bool = Field(default=False, description="음력 윤달 여부(음력일 때)")
    birth_time_range: Optional[str] = Field(
        default=None,
        description="시간 범위. 예: '14:00-14:30' / 단일 '14:00' / 미입력 가능",
    )

    question_type: QuestionType = Field(..., description="질문 유형(고정)")
    tone_strength: int = Field(
        default=50,
        ge=0,
        le=100,
        description="0=이성적/사실 기반, 100=따뜻/감성(강도 조절)",
    )

    user_question: Optional[str] = Field(
        default=None,
        description="질문유형 외 추가 질문(선택). question_type은 고정 유지",
    )


class FortuneResponse(BaseModel):
    request_id: str
    model: str

    normalized: dict = Field(
        ...,
        description="양/음력 변환 및 시간범위 정규화 결과(프론트 전달용)",
    )

    result: dict = Field(
        ...,
        description="고정 스키마 결과. (요약/해석/조언/주의 등)",
    )

    raw_text: str = Field(
        ...,
        description="모델 원문(디버깅/학습 활용)",
    )
