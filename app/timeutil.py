from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo


def user_local_to_utc(naive_local: datetime, tz_name: str) -> datetime:
    aware = naive_local.replace(tzinfo=ZoneInfo(tz_name))
    return aware.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)
