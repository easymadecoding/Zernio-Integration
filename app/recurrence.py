from __future__ import annotations

import calendar
from datetime import date, datetime, time, timedelta
from typing import Any, Optional
from zoneinfo import ZoneInfo

from dateutil.relativedelta import relativedelta


def _parse_local_time(s: str) -> time:
    parts = s.strip().split(":")
    h = int(parts[0])
    m = int(parts[1]) if len(parts) > 1 else 0
    return time(h, m, 0)


def next_occurrence_utc(
    after_utc: datetime,
    recurrence: dict[str, Any],
    tz_name: str,
) -> Optional[datetime]:
    """
    Next run as naive UTC datetime strictly after after_utc (naive UTC).
    recurrence:
      - type: "daily" | "weekly" | "monthly"
      - local_time: "HH:MM"
      - weekdays: Mon=0..Sun=6 (weekly only)
      - month_day: 1-31 (monthly only)
    """
    rtype = recurrence.get("type")
    if rtype not in {"daily", "weekly", "monthly"}:
        return None

    tz = ZoneInfo(tz_name or "UTC")
    after_aware = after_utc.replace(tzinfo=ZoneInfo("UTC")).astimezone(tz)
    local_date = after_aware.date()
    local_time = _parse_local_time(str(recurrence.get("local_time", "09:00")))

    def combine(d: date) -> datetime:
        dt_local = datetime.combine(d, local_time, tzinfo=tz)
        return dt_local.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)

    if rtype == "daily":
        return combine(local_date + timedelta(days=1))

    if rtype == "weekly":
        weekdays = sorted({int(x) for x in recurrence.get("weekdays", [])})
        if not weekdays:
            weekdays = [after_aware.weekday()]
        for add in range(1, 370):
            d = local_date + timedelta(days=add)
            if d.weekday() in weekdays:
                candidate = combine(d)
                if candidate > after_utc:
                    return candidate
        return None

    if rtype == "monthly":
        day = int(recurrence.get("month_day", local_date.day))
        cursor = date(local_date.year, local_date.month, 1) + relativedelta(months=1)
        for _ in range(36):
            _, last = calendar.monthrange(cursor.year, cursor.month)
            use_day = min(day, last)
            d = date(cursor.year, cursor.month, use_day)
            candidate = combine(d)
            if candidate > after_utc:
                return candidate
            cursor = cursor + relativedelta(months=1)

    return None
