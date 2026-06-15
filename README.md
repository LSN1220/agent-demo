# Agent Scaffold

A Python single-agent scaffold built with FastAPI, LangChain, LangGraph, Celery,
Redis, PostgreSQL, Chroma, and a lightweight Jinja2 + HTMX debug UI.

## Quick Start

```powershell
uv sync --extra dev
uv run uvicorn app.main:app --reload
```

If the environment is already synced and you want to avoid another dependency
resolution pass, run commands directly through the virtualenv:

```powershell
.venv\Scripts\python.exe -m pytest tests/unit tests/contract -q
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Enable the full agent stack when you need LangChain and LangGraph packages:

```powershell
uv sync --extra dev --extra agent
```

Enable the RAG profile when you need Chroma, FastEmbed, and document parsing:

```powershell
uv sync --extra dev --extra agent --extra rag
```

Enable integration-test tooling when you need Testcontainers:

```powershell
uv sync --extra dev --extra integration
```

Open:

- API docs: `http://localhost:8000/docs`
- Debug UI: `http://localhost:8000/debug`

## Docker Compose

```powershell
docker compose up --build
```

The default compose stack is for local development and lightweight deployment.
It starts FastAPI, Redis, PostgreSQL, Chroma, Celery worker, Prometheus, and
Grafana.

## Configuration

Base configuration lives in `config/settings.yaml`, then environment-specific
overrides such as `config/settings.prod.yaml` are merged on top. Local
development uses `tasks.store_backend: memory` so the API starts without a
database migration step. Production config switches to
`tasks.store_backend: sqlalchemy`, which stores task metadata in PostgreSQL via
SQLAlchemy and Alembic migrations.

## Design

See `docs/architecture/design.md` for the architecture, boundaries, and
implementation order.

## Verification

```powershell
.venv\Scripts\python.exe -m pytest tests/unit tests/contract -q
.venv\Scripts\python.exe -m compileall app tests scripts
```
