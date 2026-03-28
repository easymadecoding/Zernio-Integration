from __future__ import annotations

import uuid
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from sqlalchemy import case, or_
from sqlmodel import col, desc, select

from app.activity import log_activity
from app.config import get_settings
from app.deps import SessionDep
from app.models import ActivityLog, ContentItem, PostStatus, QueuePost
from app.queue_ops import add_queue_post
from app.schemas import (
    ActivityOut,
    ContentOut,
    CreateQueueBody,
    DashboardOut,
    MetaOut,
    QueuePostOut,
    SchedulePostBody,
    UpcomingRowOut,
)
from app.serialize import activity_out, content_out, queue_out
from app.services.zernio import ZernioService
from app.timeutil import user_local_to_utc

router = APIRouter()


@router.get("/meta", response_model=MetaOut)
def api_meta():
    s = get_settings()
    z = ZernioService(s)
    return MetaOut(
        zernio_configured=z.configured,
        worker_timezone=s.worker_timezone,
        default_platforms=[
            {"platform": p, "accountId": a} for p, a in s.zernio_default_platforms
        ],
    )


@router.get("/dashboard", response_model=DashboardOut)
def api_dashboard(session: SessionDep):
    posts = list(session.exec(select(QueuePost)).all())
    status_counts: dict[str, int] = Counter(p.status.value for p in posts)
    for k in ("queued", "scheduled", "posting", "posted", "failed", "cancelled"):
        status_counts.setdefault(k, 0)
    recent_failed = list(
        session.exec(
            select(QueuePost)
            .where(QueuePost.status == PostStatus.failed)
            .order_by(desc(QueuePost.updated_at))
            .limit(5)
        ).all()
    )
    recent_log = list(
        session.exec(select(ActivityLog).order_by(desc(ActivityLog.created_at)).limit(12)).all()
    )
    upcoming = list(
        session.exec(
            select(QueuePost)
            .where(
                or_(
                    QueuePost.status == PostStatus.scheduled,
                    QueuePost.status == PostStatus.queued,
                )
            )
            .order_by(
                case((col(QueuePost.scheduled_for).is_(None), 0), else_=1),
                col(QueuePost.scheduled_for),
            )
            .limit(8)
        ).all()
    )
    up_ids = {u.content_id for u in upcoming}
    content_by_id: dict[str, ContentItem] = {}
    if up_ids:
        content_by_id = {
            c.id: c
            for c in session.exec(select(ContentItem).where(col(ContentItem.id).in_(up_ids))).all()
        }
    upcoming_out = [
        UpcomingRowOut(
            post=queue_out(u),
            content=content_out(content_by_id[u.content_id])
            if u.content_id in content_by_id
            else None,
        )
        for u in upcoming
    ]
    return DashboardOut(
        status_counts=status_counts,
        recent_failed=[queue_out(r) for r in recent_failed],
        recent_log=[activity_out(x) for x in recent_log],
        upcoming=upcoming_out,
    )


@router.get("/content", response_model=list[ContentOut])
def api_list_content(session: SessionDep):
    items = list(session.exec(select(ContentItem).order_by(desc(ContentItem.created_at))).all())
    return [content_out(i) for i in items]


@router.post("/content")
async def api_create_content(
    session: SessionDep,
    title: str = Form(""),
    caption: str = Form(""),
    notes: str = Form(""),
    file: UploadFile | None = File(None),
):
    s = get_settings()
    rel: str | None = None
    if file and file.filename:
        safe = "".join(c for c in file.filename if c.isalnum() or c in "._-")
        uid = uuid.uuid4().hex[:10]
        name = f"{uid}_{safe}"
        dest = s.media_root / name
        dest.write_bytes(await file.read())
        rel = name
    item = ContentItem(title=title or None, caption=caption, notes=notes or None, media_relpath=rel)
    session.add(item)
    session.commit()
    session.refresh(item)
    log_activity(session, f"Created content {item.id}: {title or '(untitled)'}")
    session.commit()
    return content_out(item)


@router.delete("/content/{content_id}")
def api_delete_content(content_id: str, session: SessionDep):
    item = session.get(ContentItem, content_id)
    if not item:
        raise HTTPException(404)
    for qp in session.exec(select(QueuePost).where(QueuePost.content_id == content_id)).all():
        session.delete(qp)
    session.delete(item)
    session.commit()
    return {"ok": True}


@router.get("/queue", response_model=list[QueuePostOut])
def api_queue(session: SessionDep, status: Optional[str] = None):
    stmt = select(QueuePost).order_by(desc(QueuePost.created_at))
    if status:
        try:
            st = PostStatus(status)
            stmt = stmt.where(QueuePost.status == st)
        except ValueError:
            pass
    rows = list(session.exec(stmt).all())
    return [queue_out(r) for r in rows]


@router.get("/queue/detail")
def api_queue_detail(session: SessionDep, status: Optional[str] = None):
    stmt = select(QueuePost).order_by(desc(QueuePost.created_at))
    if status:
        try:
            st = PostStatus(status)
            stmt = stmt.where(QueuePost.status == st)
        except ValueError:
            pass
    rows = list(session.exec(stmt).all())
    ids = {r.content_id for r in rows}
    content_map: dict[str, ContentItem] = {}
    if ids:
        content_map = {
            c.id: c
            for c in session.exec(select(ContentItem).where(col(ContentItem.id).in_(ids))).all()
        }
    return {
        "posts": [queue_out(r) for r in rows],
        "content": {k: content_out(v) for k, v in content_map.items()},
    }


@router.post("/queue", response_model=QueuePostOut)
def api_add_queue(body: CreateQueueBody, session: SessionDep):
    s = get_settings()
    try:
        qp = add_queue_post(
            session,
            s,
            content_id=body.content_id,
            mode=body.mode,
            scheduled_local=body.scheduled_local,
            recurrence_type=body.recurrence_type,
            local_time=body.local_time,
            weekdays_csv=body.weekdays_csv,
            month_day=body.month_day,
        )
    except ValueError as e:
        msg = str(e)
        code = 404 if "not found" in msg.lower() else 400
        raise HTTPException(code, msg) from e
    return queue_out(qp)


@router.post("/queue/{post_id}/cancel")
def api_cancel(post_id: str, session: SessionDep):
    row = session.get(QueuePost, post_id)
    if row and row.status not in (PostStatus.posted, PostStatus.cancelled):
        row.status = PostStatus.cancelled
        row.updated_at = datetime.utcnow()
        session.add(row)
        session.commit()
        log_activity(session, "Cancelled", queue_post_id=post_id)
        session.commit()
    return {"ok": True}


@router.post("/queue/{post_id}/retry")
def api_retry(post_id: str, session: SessionDep):
    row = session.get(QueuePost, post_id)
    if row and row.status == PostStatus.failed:
        row.status = PostStatus.scheduled
        row.scheduled_for = datetime.utcnow() + timedelta(minutes=1)
        row.updated_at = datetime.utcnow()
        row.last_error = None
        session.add(row)
        session.commit()
        log_activity(session, "Retry scheduled (+1 min)", queue_post_id=post_id)
        session.commit()
    return {"ok": True}


@router.post("/queue/{post_id}/schedule")
def api_schedule_post(post_id: str, body: SchedulePostBody, session: SessionDep):
    s = get_settings()
    row = session.get(QueuePost, post_id)
    if not row:
        raise HTTPException(404)
    if row.status in (PostStatus.posted, PostStatus.cancelled):
        return {"ok": False, "reason": "immutable status"}
    naive = datetime.fromisoformat(body.scheduled_local)
    row.scheduled_for = user_local_to_utc(naive, s.worker_timezone)
    row.status = PostStatus.scheduled
    row.updated_at = datetime.utcnow()
    session.add(row)
    session.commit()
    log_activity(session, "Updated schedule", queue_post_id=post_id)
    session.commit()
    return {"ok": True}


@router.get("/activity", response_model=list[ActivityOut])
def api_activity(session: SessionDep, limit: int = 200):
    logs = list(
        session.exec(select(ActivityLog).order_by(desc(ActivityLog.created_at)).limit(limit)).all()
    )
    return [activity_out(x) for x in logs]
