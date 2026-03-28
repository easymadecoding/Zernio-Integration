from __future__ import annotations

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlmodel import Session, select

from app.activity import log_activity
from app.config import get_settings
from app.database import engine, init_db
from app.models import ContentItem, LogLevel, PostStatus, QueuePost
from app.recurrence import next_occurrence_utc
from app.services.zernio import ZernioError, ZernioService


def _default_platforms(settings) -> list[dict[str, str]]:
    return [
        {"platform": p, "accountId": a} for p, a in settings.zernio_default_platforms
    ]


def _media_path(settings, item: ContentItem) -> Optional[str]:
    if not item.media_relpath:
        return None
    p = (settings.media_root / item.media_relpath).resolve()
    root = settings.media_root.resolve()
    try:
        p.relative_to(root)
    except ValueError:
        return None
    if not p.is_file():
        return None
    return str(p)


async def process_due_post(session: Session, zp: QueuePost, zsvc: ZernioService) -> None:
    settings = get_settings()
    content = session.get(ContentItem, zp.content_id)
    if not content:
        zp.status = PostStatus.failed
        zp.last_error = "Content item missing"
        zp.updated_at = datetime.utcnow()
        session.add(zp)
        log_activity(
            session,
            f"Failed queue item {zp.id}: missing content",
            queue_post_id=zp.id,
            level=LogLevel.error,
        )
        session.commit()
        return

    platforms = zp.platforms_json or _default_platforms(settings)
    if not platforms:
        zp.status = PostStatus.failed
        zp.last_error = (
            "No platforms configured (set ZERNIO_DEFAULT_PLATFORMS or per-post override)"
        )
        zp.updated_at = datetime.utcnow()
        session.add(zp)
        log_activity(
            session,
            f"No platforms for post {zp.id}",
            queue_post_id=zp.id,
            level=LogLevel.error,
        )
        session.commit()
        return

    media_path = _media_path(settings, content)
    media_url: Optional[str] = None
    media_mime: Optional[str] = None

    try:
        if media_path:
            media_url, media_mime = await zsvc.upload_file(Path(media_path))

        result = await zsvc.create_post(
            content=content.caption,
            platforms=platforms,
            media_public_url=media_url,
            media_mime=media_mime,
            publish_now=True,
            timezone=zp.timezone or settings.worker_timezone,
        )

        zp.status = PostStatus.posted
        zp.zernio_post_id = result.zernio_post_id
        zp.posted_at = datetime.utcnow()
        zp.last_error = None
        zp.updated_at = datetime.utcnow()
        session.add(zp)
        log_activity(
            session,
            f"Published to Zernio: {result.zernio_post_id}",
            queue_post_id=zp.id,
            details={"platforms": platforms},
        )

        if zp.recurrence_json:
            nxt = next_occurrence_utc(
                zp.posted_at,
                zp.recurrence_json,
                zp.timezone or settings.worker_timezone,
            )
            if nxt:
                series = zp.series_id or zp.id
                child = QueuePost(
                    content_id=zp.content_id,
                    status=PostStatus.scheduled,
                    scheduled_for=nxt,
                    timezone=zp.timezone,
                    platforms_json=zp.platforms_json,
                    recurrence_json=zp.recurrence_json,
                    series_id=series,
                )
                session.add(child)
                log_activity(
                    session,
                    f"Scheduled next recurring slot at {nxt.isoformat()}Z",
                    queue_post_id=child.id,
                )
        session.commit()
    except ZernioError as e:
        zp.status = PostStatus.failed
        zp.last_error = str(e)[:2000]
        zp.attempt_count = zp.attempt_count + 1
        zp.updated_at = datetime.utcnow()
        session.add(zp)
        log_activity(
            session,
            f"Zernio error: {e}",
            queue_post_id=zp.id,
            level=LogLevel.error,
            details={"body": getattr(e, "body", None)},
        )
        session.commit()


async def worker_loop() -> None:
    settings = get_settings()
    init_db()
    zsvc = ZernioService(settings)
    if not zsvc.configured:
        print("ZERNIO_API_KEY missing — worker idle until configured")

    while True:
        if zsvc.configured:
            now = datetime.utcnow()
            with Session(engine) as session:
                stmt = (
                    select(QueuePost)
                    .where(QueuePost.status == PostStatus.scheduled)
                    .where(QueuePost.scheduled_for != None)  # noqa: E711
                    .where(QueuePost.scheduled_for <= now)
                    .order_by(QueuePost.scheduled_for)
                    .limit(5)
                )
                due = list(session.exec(stmt).all())
                for qp in due:
                    qp.status = PostStatus.posting
                    qp.updated_at = datetime.utcnow()
                    session.add(qp)
                session.commit()

                for qp in due:
                    with Session(engine) as inner:
                        row = inner.get(QueuePost, qp.id)
                        if row and row.status == PostStatus.posting:
                            await process_due_post(inner, row, zsvc)

        await asyncio.sleep(settings.worker_poll_seconds)


def main() -> None:
    asyncio.run(worker_loop())


if __name__ == "__main__":
    main()
