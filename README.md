# Zernio Queue

Local tool to queue short-form clips, schedule slots (including recurring), and **publish via [Zernio](https://zernio.com)**. **Next.js** is the UI; **FastAPI** is the API + media; **`python -m app.worker`** publishes when posts are due.

## Start it (minimal)

**One-time:** Python venv + deps, Node deps, env files.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate — do this before any Python command below
python -m pip install -r requirements.txt
cp .env.example .env

npm install
cp web/.env.local.example web/.env.local
```

Edit **`.env`**: set `ZERNIO_API_KEY`, `ZERNIO_DEFAULT_PLATFORMS` (`instagram:<id>,tiktok:<id>` from the Zernio dashboard), and `WORKER_TIMEZONE`. If you change the UI port from **3001**, add that URL to `CORS_ORIGINS`.  
Edit **`web/.env.local`** only if the API is not at `http://127.0.0.1:8765`.

**Every time — three terminals** from repo root. In terminals 1 and 3, run **`source .venv/bin/activate`** first (so `python` and installed tools are on your `PATH`).

| Terminal | Command |
|----------|---------|
| 1 — API | `python -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload` |
| 2 — UI | `npm run dev` → open **http://localhost:3001** |
| 3 — Publisher | `python -m app.worker` |

**If you get `command not found: uvicorn` or `python`:** you skipped activating the venv, or macOS only has `python3`. Either run `source .venv/bin/activate` and try again, or call the venv directly:  
`.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload` and `.venv/bin/python -m app.worker`.

**`Address already in use` on 8765:** another API instance is still running. Stop it (`Ctrl+C` in that terminal) or free the port, e.g. `kill $(lsof -t -iTCP:8765 -sTCP:LISTEN)`.

API docs: **http://127.0.0.1:8765/docs**. Without a valid `ZERNIO_API_KEY`, the worker keeps running but will not post.

## What you get

Dashboard, content library, scheduler (one-off + daily/weekly/monthly recurrence), queue (filters, cancel, retry, set time), activity log. Zernio HTTP lives in `app/services/zernio.py`.

## Layout

| `app/main.py`, `app/api.py` | FastAPI + `/api/*` + `/media/*` |
| `app/worker.py` | Due posts → Zernio |
| `web/` | Next.js App Router (TypeScript) |
| `data/` | SQLite + uploads (gitignored) |

## Notes

Scheduling is local: the worker uses Zernio **`publishNow`** at your slot time. Keep the API on `127.0.0.1`; don’t commit `.env` or `.env.local`.

**Zernio API:** [https://docs.zernio.com](https://docs.zernio.com)
