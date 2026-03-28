from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.api import router as api_router
from app.config import get_settings
from app.database import engine, init_db

app = FastAPI(title="Zernio Queue API", version="0.2.0")

_s = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=_s.cors_origins or ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.on_event("startup")
def _startup() -> None:
    s = get_settings()
    s.media_root.mkdir(parents=True, exist_ok=True)
    if str(engine.url).startswith("sqlite"):
        dbp = engine.url.database
        if dbp and dbp != ":memory:":
            Path(dbp).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
    init_db()


@app.get("/")
def root():
    return {
        "service": "zernio-queue",
        "docs": "/docs",
        "api": "/api/meta",
    }


@app.get("/media/{name}")
def serve_media(name: str):
    s = get_settings()
    path = (s.media_root / name).resolve()
    try:
        path.relative_to(s.media_root.resolve())
    except ValueError:
        raise HTTPException(404)
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path)
