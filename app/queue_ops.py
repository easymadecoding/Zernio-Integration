from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any, Optional

from sqlmodel import Session

from app.activity import log_activity
from app.config import Settings
from app.models import ContentItem, PostStatus, QueuePost
from app.recurrence import next_occurrence_utc
from app.timeutil import user_local_to_utc


def build_recurrence(
    recurrence_type: str,
    *,
    local_time: str,
    weekdays_csv: str,
    month_day: int,
) -> Optional[dict[str, Any]]:
    if recurrence_type == "none":
        return None
    if recurrence_type == "daily":
        return {"type": "daily", "local_time": local_time}
    if recurrence_type == "weekly":
        days = [int(x.strip()) for x in weekdays_csv.split(",") if x.strip().isdigit()]
        return {"type": "weekly", "local_time": local_time, "weekdays": days or [0]}
    if recurrence_type == "monthly":
        return {
            "type": "monthly",
            "local_time": local_time,
            "month_day": month_day,
        }
    return None


def add_queue_post(
    session: Session,
    settings: Settings,
    *,
    content_id: str,
    mode: str,
    scheduled_local: str,
    recurrence_type: str,
    local_time: str,
    weekdays_csv: str,
    month_day: int,
) -> QueuePost:
    item = session.get(ContentItem, content_id)
    if not item:
        raise ValueError("Content not found")

    rec = build_recurrence(
        recurrence_type,
        local_time=local_time,
        weekdays_csv=weekdays_csv,
        month_day=month_day,
    )

    if mode == "backlog":
        qp = QueuePost(
            content_id=content_id,
            status=PostStatus.queued,
            scheduled_for=None,
            timezone=settings.worker_timezone,
            recurrence_json=rec,
            series_id=str(uuid.uuid4()) if rec else None,
        )
        session.add(qp)
        session.commit()
        session.refresh(qp)
        log_activity(
            session,
            f"Queued (backlog) for content {content_id}",
            queue_post_id=qp.id,
        )
        session.commit()
        return qp

    if not scheduled_local.strip():
        raise ValueError("Pick a date/time or choose backlog")

    naive = datetime.fromisoformat(scheduled_local)
    when_utc = user_local_to_utc(naive, settings.worker_timezone)
    now = datetime.utcnow()
    first = when_utc
    if rec and first <= now:
        nxt = next_occurrence_utc(now, rec, settings.worker_timezone)
        first = nxt or (now + timedelta(minutes=2))

    qp = QueuePost(
        content_id=content_id,
        status=PostStatus.scheduled,
        scheduled_for=first,
        timezone=settings.worker_timezone,
        recurrence_json=rec,
        series_id=str(uuid.uuid4()) if rec else None,
    )
    session.add(qp)
    session.commit()
    session.refresh(qp)
    log_activity(
        session,
        f"Scheduled post for {first.isoformat()}Z",
        queue_post_id=qp.id,
        details={"recurrence": rec},
    )
    session.commit()
    return qp
