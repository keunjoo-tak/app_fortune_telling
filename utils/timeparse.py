from __future__ import annotations

from dataclasses import dataclass
from datetime import time
from typing import Optional


@dataclass(frozen=True)
class TimeRange:
    start: Optional[time]
    end: Optional[time]


def _parse_hhmm(s: str) -> time:
    hh, mm = s.strip().split(":")
    return time(hour=int(hh), minute=int(mm))


def parse_time_range(s: str | None) -> TimeRange:
    """
    허용 예:
    - "14:00-14:30"
    - "14:00 ~ 14:30"
    - "14:00"  (단일시각)
    - None (미입력)
    """
    if not s:
        return TimeRange(start=None, end=None)

    cleaned = s.replace(" ", "").replace("~", "-")
    if "-" not in cleaned:
        t = _parse_hhmm(cleaned)
        return TimeRange(start=t, end=t)

    a, b = cleaned.split("-", 1)
    return TimeRange(start=_parse_hhmm(a), end=_parse_hhmm(b))
