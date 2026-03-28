from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _parse_csv_list(raw: str) -> list[str]:
    return [x.strip() for x in raw.split(",") if x.strip()]


def _parse_default_platforms(raw: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" not in part:
            continue
        plat, acc = part.split(":", 1)
        plat, acc = plat.strip().lower(), acc.strip()
        if plat and acc:
            out.append((plat, acc))
    return out


@dataclass(frozen=True)
class Settings:
    app_host: str
    app_port: int
    database_url: str
    media_root: Path
    zernio_api_key: str
    zernio_base_url: str
    zernio_default_platforms: list[tuple[str, str]]
    worker_poll_seconds: float
    worker_timezone: str
    cors_origins: list[str]


def get_settings() -> Settings:
    raw_platforms = os.getenv("ZERNIO_DEFAULT_PLATFORMS", "")
    cors_default = "http://localhost:3001,http://127.0.0.1:3001"
    return Settings(
        app_host=os.getenv("APP_HOST", "127.0.0.1"),
        app_port=int(os.getenv("APP_PORT", "8765")),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./data/zernio_scheduler.db"),
        media_root=Path(os.getenv("MEDIA_ROOT", "./data/media")).resolve(),
        zernio_api_key=os.getenv("ZERNIO_API_KEY", ""),
        zernio_base_url=os.getenv("ZERNIO_BASE_URL", "https://zernio.com/api").rstrip(
            "/"
        ),
        zernio_default_platforms=_parse_default_platforms(raw_platforms),
        worker_poll_seconds=float(os.getenv("WORKER_POLL_SECONDS", "30")),
        worker_timezone=os.getenv("WORKER_TIMEZONE", "UTC"),
        cors_origins=_parse_csv_list(os.getenv("CORS_ORIGINS", cors_default)),
    )
