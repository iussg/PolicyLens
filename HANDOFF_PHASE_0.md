# HANDOFF: Phase 0 — Project Scaffolding

## Gate Checks

| Check | Status |
|---|---|
| Git repository initialized | ✅ |
| Project directory structure created | ✅ |
| `pyproject.toml` with all dependencies defined | ✅ |
| `.env` and `.env.example` configured | ✅ |
| `docker-compose.yml` (Postgres, Qdrant, MLflow) | ✅ |
| `core/config.py` — Pydantic settings | ✅ |
| `core/database.py` — SQLAlchemy session mgmt | ✅ |
| `core/logging_config.py` — structured logging | ✅ |
| `models/document.py` — Document ORM | ✅ |
| `models/clause.py` — Clause ORM | ✅ |
| `models/contradiction.py` — Contradiction ORM | ✅ |
| `main.py` — FastAPI app with lifespan + CORS | ✅ |
| `tests/conftest.py` — SQLite in-memory fixture | ✅ |
| `Makefile` — dev commands | ✅ |
| All imports verified clean | ✅ |
| 6 pytest tests pass (segmenter suite) | ✅ |

## Known Blockers

- **Docker Desktop** failed to start on this machine. Postgres, Qdrant, and MLflow services are defined in `docker-compose.yml` but not yet running. To start them: ensure Docker Desktop is launched then run `docker-compose up -d` from the project root.
- **ML libraries** (torch, sentence_transformers, transformers) are **not installed** in the current environment. All imports are lazy so the server starts without them. To install: `pip install torch sentence-transformers transformers`.

## How to Run

```bash
# 1. Start infrastructure (requires Docker Desktop running)
docker-compose up -d

# 2. Start API server
cd backend
uvicorn app.main:app --reload --port 8000

# 3. Check health
curl http://localhost:8000/health

# 4. Start frontend
cd frontend
npm run dev
```

## Phase 0 Files Created

```
backend/
  app/
    main.py                   ← FastAPI entry point, all routes wired
    core/config.py            ← Pydantic settings
    core/database.py          ← SQLAlchemy, init_db()
    core/logging_config.py    ← Centralized logging
    models/document.py        ← Document ORM model
    models/clause.py          ← Clause ORM model
    models/contradiction.py   ← Contradiction ORM model
  tests/conftest.py           ← pytest SQLite fixture
  pyproject.toml              ← all dependencies defined
  .env / .env.example
  alembic/env.py
docker-compose.yml
Makefile
```

---

## ✅ Phase 0 is COMPLETE. Proceed to Phase 1.
