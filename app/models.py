from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import Column
from sqlalchemy.types import JSON
from sqlmodel import Field, SQLModel


def _uuid() -> str:
    return str(uuid.uuid4())


class PostStatus(str, enum.Enum):
    queued = "queued"
    scheduled = "scheduled"
    posting = "posting"
    posted = "posted"
    failed = "failed"
    cancelled = "cancelled"


class LogLevel(str, enum.Enum):
    info = "info"
    warning = "warning"
    error = "error"


class ContentItem(SQLModel, table=True):
    __tablename__ = "content_item"

    id: str = Field(default_factory=_uuid, primary_key=True)
    title: Optional[str] = None
    caption: str = ""
    # Relative path under MEDIA_ROOT, or empty for caption-only drafts
    media_relpath: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class QueuePost(SQLModel, table=True):
    __tablename__ = "queue_post"

    id: str = Field(default_factory=_uuid, primary_key=True)
    content_id: str = Field(foreign_key="content_item.id")
    status: PostStatus = Field(default=PostStatus.queued)
    scheduled_for: Optional[datetime] = Field(default=None, index=True)
    # IANA tz used when interpreting recurrence & displaying
    timezone: str = "UTC"
    # Override defaults; list of { "platform": "instagram", "accountId": "..." }
    platforms_json: Optional[list[dict[str, str]]] = Field(
        default=None,
        sa_column=Column(JSON),
    )
    # Recurrence: null = one-shot. After post, next row is spawned if set.
    recurrence_json: Optional[dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    series_id: Optional[str] = Field(default=None, index=True)
    zernio_post_id: Optional[str] = None
    last_error: Optional[str] = None
    attempt_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    posted_at: Optional[datetime] = None


class ActivityLog(SQLModel, table=True):
    __tablename__ = "activity_log"

    id: str = Field(default_factory=_uuid, primary_key=True)
    queue_post_id: Optional[str] = Field(default=None, index=True)
    level: LogLevel = LogLevel.info
    message: str
    details_json: Optional[dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
