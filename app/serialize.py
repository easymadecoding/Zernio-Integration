from __future__ import annotations

from app.models import ActivityLog, ContentItem, PostStatus, QueuePost
from app.schemas import ActivityOut, ContentOut, QueuePostOut


def content_out(item: ContentItem) -> ContentOut:
    return ContentOut(
        id=item.id,
        title=item.title,
        caption=item.caption,
        media_relpath=item.media_relpath,
        notes=item.notes,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def queue_out(row: QueuePost) -> QueuePostOut:
    st = row.status
    status_val = st.value if isinstance(st, PostStatus) else str(st)
    return QueuePostOut(
        id=row.id,
        content_id=row.content_id,
        status=status_val,
        scheduled_for=row.scheduled_for,
        timezone=row.timezone,
        platforms_json=row.platforms_json,
        recurrence_json=row.recurrence_json,
        series_id=row.series_id,
        zernio_post_id=row.zernio_post_id,
        last_error=row.last_error,
        attempt_count=row.attempt_count,
        created_at=row.created_at,
        updated_at=row.updated_at,
        posted_at=row.posted_at,
    )


def activity_out(log: ActivityLog) -> ActivityOut:
    lv = log.level
    return ActivityOut(
        id=log.id,
        queue_post_id=log.queue_post_id,
        level=lv.value if hasattr(lv, "value") else str(lv),
        message=log.message,
        details_json=log.details_json,
        created_at=log.created_at,
    )
