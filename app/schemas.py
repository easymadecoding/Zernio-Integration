from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class ContentOut(BaseModel):
    id: str
    title: Optional[str]
    caption: str
    media_relpath: Optional[str]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime


class QueuePostOut(BaseModel):
    id: str
    content_id: str
    status: str
    scheduled_for: Optional[datetime]
    timezone: str
    platforms_json: Optional[list[dict[str, str]]]
    recurrence_json: Optional[dict[str, Any]]
    series_id: Optional[str]
    zernio_post_id: Optional[str]
    last_error: Optional[str]
    attempt_count: int
    created_at: datetime
    updated_at: datetime
    posted_at: Optional[datetime]


class ActivityOut(BaseModel):
    id: str
    queue_post_id: Optional[str]
    level: str
    message: str
    details_json: Optional[dict[str, Any]]
    created_at: datetime


class MetaOut(BaseModel):
    zernio_configured: bool
    worker_timezone: str
    default_platforms: list[dict[str, str]]


class UpcomingRowOut(BaseModel):
    post: QueuePostOut
    content: Optional[ContentOut]


class DashboardOut(BaseModel):
    status_counts: dict[str, int]
    recent_failed: list[QueuePostOut]
    recent_log: list[ActivityOut]
    upcoming: list[UpcomingRowOut]


class CreateQueueBody(BaseModel):
    content_id: str
    mode: str = "datetime"
    scheduled_local: str = ""
    recurrence_type: str = "none"
    local_time: str = "10:00"
    weekdays_csv: str = "0,2,4"
    month_day: int = Field(default=1, ge=1, le=31)


class SchedulePostBody(BaseModel):
    scheduled_local: str
