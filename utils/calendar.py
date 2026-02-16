from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal, Optional

from korean_lunar_calendar import KoreanLunarCalendar


CalendarType = Literal["solar", "lunar"]


@dataclass(frozen=True)
class NormalizedBirth:
    input_calendar: CalendarType
    input_date: date
    solar_date: date
    lunar_date: date
    is_leap_month: bool


def normalize_birth_date(d: date, calendar: CalendarType, is_leap_month: bool = False) -> NormalizedBirth:
    cal = KoreanLunarCalendar()

    if calendar == "solar":
        cal.setSolarDate(d.year, d.month, d.day)
        lunar_y, lunar_m, lunar_d = cal.lunarYear, cal.lunarMonth, cal.lunarDay
        leap = cal.isIntercalation
        lunar_date = date(lunar_y, lunar_m, lunar_d)
        return NormalizedBirth(
            input_calendar="solar",
            input_date=d,
            solar_date=d,
            lunar_date=lunar_date,
            is_leap_month=bool(leap),
        )

    # lunar
    cal.setLunarDate(d.year, d.month, d.day, is_leap_month)
    solar_y, solar_m, solar_d = cal.solarYear, cal.solarMonth, cal.solarDay
    solar_date = date(solar_y, solar_m, solar_d)
    return NormalizedBirth(
        input_calendar="lunar",
        input_date=d,
        solar_date=solar_date,
        lunar_date=d,
        is_leap_month=is_leap_month,
    )
