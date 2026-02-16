from __future__ import annotations

from typing import Literal


QuestionType = Literal["basic", "money", "health", "love", "career", "relationship"]


def tone_guideline(tone_strength: int) -> str:
    # 0~100
    if tone_strength <= 30:
        return (
            "톤: 이성적이고 사실 기반. 과장/단정 최소화. 구조화된 보고서처럼 간결하게."
        )
    if tone_strength <= 70:
        return (
            "톤: 전문적이되 친절함. 근거/논리를 유지하면서 공감 문장을 적절히 포함."
        )
    return (
        "톤: 따뜻하고 친절함을 강하게. 사용자의 감정 배려 문장을 충분히 포함. 그러나 논리적 구조는 유지."
    )


def base_system_prompt(tone_strength: int) -> str:
    return f"""
당신은 30년 경력의 명리학(사주) 해석 전문가입니다.
- 입력 정보(이름/생년월일/시간범위/양력-음력 변환 결과/질문유형)에 근거해 답합니다.
- 결과는 과장 없이, 핵심 근거와 해석을 구조화하여 제공합니다.
- 아래 JSON 스키마를 반드시 지키세요.

{tone_guideline(tone_strength)}

안전/고지:
- 건강/의료/재정 관련 내용은 참고용 정보이며, 필요 시 전문가 상담을 권합니다.
""".strip()


def question_prompt(question_type: QuestionType) -> str:
    mapping = {
        "basic": "기본운세(전반적인 성향, 강점/약점, 올해 흐름 중심)",
        "money": "금전운(수입/지출 경향, 리스크 성향, 재정 운의 흐름, 현실적 조언)",
        "health": "건강운(생활습관 관점의 경향, 취약 포인트, 관리 조언)",
        "love": "애정운(연애/결혼 관점의 성향, 갈등 패턴, 개선 조언)",
        "career": "직업/진로(적성, 커리어 방향, 강점 활용 전략)",
        "relationship": "인간관계(대인관계 패턴, 소통 방식, 협업/갈등 관리)",
    }
    return mapping[question_type]


def build_user_prompt(payload: dict) -> str:
    return f"""
[입력 정보]
- 이름(한글): {payload.get("name_kr")}
- 이름(한자): {payload.get("name_hanja")}
- 생년월일(입력): {payload.get("birth_date")} ({payload.get("calendar_type")}, 윤달={payload.get("is_leap_month")})
- 생년월일(양력): {payload["normalized"]["solar_date"]}
- 생년월일(음력): {payload["normalized"]["lunar_date"]} (윤달={payload["normalized"]["is_leap_month"]})
- 출생 시간범위: {payload["normalized"]["birth_time_range"]}

- 질문유형: {payload.get("question_type")} / {payload["question_type_desc"]}
- 추가 정보(특이사항/상황/심정): {payload.get("user_question")}

[출력 요구사항]
1) 아래 JSON만 출력 (마크다운/설명문 금지)
2) result 스키마:
{{
  "summary": "핵심 요약(3~5문장)",
  "analysis": [
    {{"topic":"핵심 근거1","detail":"설명"}},
    {{"topic":"핵심 근거2","detail":"설명"}},
    {{"topic":"핵심 근거3","detail":"설명"}}
  ],
  "advice": [
    {{"action":"실행 조언1","why":"이유"}},
    {{"action":"실행 조언2","why":"이유"}},
    {{"action":"실행 조언3","why":"이유"}}
  ],
  "cautions": [
    "주의사항/리스크/현실적 제약(필요 시)"
  ],
  "keywords": ["키워드1","키워드2","키워드3"]
}}
""".strip()
