from __future__ import annotations

from typing import Any, Optional

from sqlmodel import Session

from app.models import ActivityLog, LogLevel


def log_activity(
    session: Session,
    message: str,
    *,
    level: LogLevel = LogLevel.info,
    queue_post_id: Optional[str] = None,
    details: Optional[dict[str, Any]] = None,
) -> None:
    session.add(
        ActivityLog(
            message=message,
            level=level,
            queue_post_id=queue_post_id,
            details_json=details,
        )
    )
