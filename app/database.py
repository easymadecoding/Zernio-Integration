from __future__ import annotations

from pathlib import Path

from sqlalchemy.engine.url import make_url
from sqlmodel import Session, SQLModel, create_engine

from app.config import get_settings

_settings = get_settings()

if _settings.database_url.startswith("sqlite"):
    u = make_url(_settings.database_url)
    if u.database and u.database != ":memory__":
        Path(u.database).expanduser().parent.mkdir(parents=True, exist_ok=True)

connect_args = {"check_same_thread": False} if _settings.database_url.startswith(
    "sqlite"
) else {}

engine = create_engine(
    _settings.database_url,
    echo=False,
    connect_args=connect_args,
)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


