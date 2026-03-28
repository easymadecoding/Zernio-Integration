from __future__ import annotations

import mimetypes
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import httpx

from app.config import Settings


class ZernioError(Exception):
    def __init__(self, message: str, *, status_code: int | None = None, body: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.body = body


@dataclass
class CreatedPostResult:
    zernio_post_id: str
    raw: dict[str, Any]


def _guess_type(path: Path) -> tuple[str, str]:
    mime, _ = mimetypes.guess_type(str(path))
    if mime:
        return path.name, mime
    ext = path.suffix.lower()
    if ext in {".mp4", ".mov", ".webm"}:
        return path.name, "video/mp4" if ext != ".webm" else "video/webm"
    if ext in {".jpg", ".jpeg"}:
        return path.name, "image/jpeg"
    if ext == ".png":
        return path.name, "image/png"
    return path.name, "application/octet-stream"


def _media_item_type(mime: str) -> str:
    if mime.startswith("video/"):
        return "video"
    if mime.startswith("image/"):
        return "image"
    return "video"


class ZernioService:
    """All HTTP calls to Zernio stay here."""

    def __init__(self, settings: Settings):
        self._settings = settings
        self._base = settings.zernio_base_url
        self._key = settings.zernio_api_key

    @property
    def configured(self) -> bool:
        return bool(self._key)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._key}",
            "Content-Type": "application/json",
        }

    async def presign_upload(self, file_path: Path) -> tuple[str, str]:
        """Returns (upload_url, public_url)."""
        file_name, file_type = _guess_type(file_path)
        payload = {"fileName": file_name, "fileType": file_type}
        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(
                f"{self._base}/v1/media/presign",
                headers=self._headers(),
                json=payload,
            )
        if r.status_code >= 400:
            raise ZernioError(
                f"Presign failed: {r.text}",
                status_code=r.status_code,
                body=r.text,
            )
        data = r.json()
        upload = data.get("uploadUrl") or data.get("upload_url")
        public = data.get("publicUrl") or data.get("public_url")
        if not upload or not public:
            raise ZernioError("Presign response missing URLs", body=data)
        return upload, public

    async def upload_file(self, file_path: Path) -> tuple[str, str]:
        """Upload local file to Zernio storage; returns (public_url, mime_type)."""
        _, file_type = _guess_type(file_path)
        upload_url, public_url = await self.presign_upload(file_path)
        body = file_path.read_bytes()
        async with httpx.AsyncClient(timeout=600.0) as client:
            r = await client.put(
                upload_url,
                content=body,
                headers={"Content-Type": file_type},
            )
        if r.status_code >= 400:
            raise ZernioError(
                f"Upload PUT failed: {r.status_code} {r.text}",
                status_code=r.status_code,
                body=r.text,
            )
        return public_url, file_type

    async def create_post(
        self,
        *,
        content: str,
        platforms: list[dict[str, str]],
        media_public_url: Optional[str] = None,
        media_mime: Optional[str] = None,
        scheduled_for_utc: Optional[str] = None,
        publish_now: bool = False,
        timezone: str = "UTC",
    ) -> CreatedPostResult:
        payload: dict[str, Any] = {
            "content": content or " ",
            "platforms": platforms,
            "publishNow": publish_now,
            "timezone": timezone,
        }
        if media_public_url:
            mt = media_mime or "video/mp4"
            payload["mediaItems"] = [
                {"url": media_public_url, "type": _media_item_type(mt)}
            ]
        if scheduled_for_utc and not publish_now:
            payload["scheduledFor"] = scheduled_for_utc

        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(
                f"{self._base}/v1/posts",
                headers=self._headers(),
                json=payload,
            )
        if r.status_code >= 400:
            raise ZernioError(
                f"Create post failed: {r.text}",
                status_code=r.status_code,
                body=r.text,
            )
        data = r.json()
        post = data.get("post") or data
        post_id = post.get("_id") or post.get("id")
        if not post_id:
            raise ZernioError("Create post response missing id", body=data)
        return CreatedPostResult(zernio_post_id=str(post_id), raw=data)
