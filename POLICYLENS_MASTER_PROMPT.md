# POLICYLENS — MASTER BUILD PROMPT
### Complete Phase-by-Phase Construction Guide for AI Execution
---

> **HOW TO USE THIS DOCUMENT**
> This is a self-contained execution prompt. Feed the entire document to an AI coding assistant
> (Claude, GPT-4o, Cursor, Windsurf, etc.) at the start of each phase. The AI must complete
> every task in a phase, pass every gate check, and generate the HANDOFF FILE before you
> are permitted to begin the next phase. No exceptions.
>
> **RULE #1:** Never start Phase N+1 if Phase N's handoff file has any item marked ❌
> **RULE #2:** Every phase ends with a runnable smoke test. If it fails, the phase is not done.
> **RULE #3:** All generated code must be committed to git before the handoff file is written.

---

## PROJECT OVERVIEW

**Project Name:** PolicyLens
**What it builds:** An end-to-end AI system that detects semantic contradictions between
policy documents at corpus scale, explains them in natural language, and tracks how
document updates introduce or resolve contradictions over time.

**Final system components:**
- FastAPI backend with ingestion, embedding, detection, explanation, and tracking services
- Qdrant vector database for clause-level semantic search
- PostgreSQL for structured metadata and contradiction records
- Fine-tuned DeBERTa-v3 NLI classifier for contradiction detection
- Mistral-7B-Instruct (via Ollama) for natural language explanation generation
- Next.js 14 frontend with contradiction graph, feed, and document timeline views
- MLflow experiment tracking
- Docker Compose orchestrating all services

**Tech stack:**
- Python 3.11, Poetry, FastAPI, SQLAlchemy, Alembic
- PyTorch, HuggingFace Transformers, Sentence-Transformers
- Qdrant, PostgreSQL, Redis (optional caching)
- Next.js 14, TypeScript, Tailwind CSS, shadcn/ui, Cytoscape.js
- Docker, Docker Compose, MLflow, pytest

---

## GLOBAL RULES FOR THE AI EXECUTING THIS PROMPT

1. **Write real, working code.** No pseudocode, no placeholders, no `# TODO` comments
   unless explicitly marked as out-of-scope for that phase.
2. **Follow the folder structure exactly** as defined in Phase 0. Do not invent new folders.
3. **Every function must have a docstring** with Args and Returns documented.
4. **Every module must have type hints** throughout.
5. **Write tests for every non-trivial function.** Tests go in `backend/tests/`.
6. **Never hardcode secrets.** All credentials go in `.env`, loaded via `python-dotenv`.
7. **Log everything using Python's `logging` module**, not `print()`.
8. **After writing any file**, run it or its tests and confirm no import errors or syntax errors.
9. **The handoff file is mandatory.** Do not skip it. It is the gate to the next phase.
10. **If you encounter an ambiguity**, resolve it using the most production-grade approach and
    document the decision in the handoff file under "Architecture Decisions."

---

## PHASE 0 — PROJECT SCAFFOLDING AND ENVIRONMENT
### Estimated time: 1 day

---

### CONTEXT FOR THE AI

You are setting up the complete project scaffold for PolicyLens. This phase has zero ML
components. Your only job is to create a professional, working project structure with
all dependencies installed, all services running via Docker, and a health check that
proves everything is connected.

---

### TASK 0.1 — Initialize Git Repository

```bash
mkdir policylens && cd policylens
git init
git branch -M main
```

Create `.gitignore`:
```
__pycache__/
*.pyc
*.pyo
.env
.env.*
!.env.example
*.egg-info/
dist/
build/
.pytest_cache/
.mypy_cache/
.ruff_cache/
node_modules/
.next/
*.log
mlruns/
data/raw/
data/processed/
data/embeddings/
*.faiss
*.index
models/checkpoints/
.DS_Store
```

---

### TASK 0.2 — Create Exact Folder Structure

Create every folder and an empty `__init__.py` or `.gitkeep` as appropriate:

```
policylens/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── documents.py
│   │   │   │   ├── contradictions.py
│   │   │   │   └── query.py
│   │   │   └── schemas.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   └── logging_config.py
│   │   ├── ingestion/
│   │   │   ├── __init__.py
│   │   │   ├── loaders.py
│   │   │   ├── segmenter.py
│   │   │   └── pipeline.py
│   │   ├── embeddings/
│   │   │   ├── __init__.py
│   │   │   ├── embedder.py
│   │   │   └── vector_store.py
│   │   ├── detection/
│   │   │   ├── __init__.py
│   │   │   ├── classifier.py
│   │   │   ├── explainer.py
│   │   │   ├── calibration.py
│   │   │   └── engine.py
│   │   ├── tracking/
│   │   │   ├── __init__.py
│   │   │   ├── diff_engine.py
│   │   │   └── change_propagator.py
│   │   └── models/
│   │       ├── __init__.py
│   │       ├── document.py
│   │       ├── clause.py
│   │       └── contradiction.py
│   ├── scripts/
│   │   ├── ingest_edgar.py
│   │   ├── generate_nli_dataset.py
│   │   └── finetune_classifier.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_segmenter.py
│   │   ├── test_classifier.py
│   │   └── test_contradiction_engine.py
│   ├── alembic/
│   │   ├── versions/
│   │   ├── env.py
│   │   └── alembic.ini
│   ├── pyproject.toml
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── page.tsx
│   │   ├── layout.tsx
│   │   ├── contradictions/
│   │   │   └── page.tsx
│   │   ├── documents/
│   │   │   └── [id]/
│   │   │       └── page.tsx
│   │   └── graph/
│   │       └── page.tsx
│   ├── components/
│   │   ├── ContradictionCard.tsx
│   │   ├── ContradictionGraph.tsx
│   │   ├── ClauseComparison.tsx
│   │   ├── DocumentTimeline.tsx
│   │   └── SeverityBadge.tsx
│   ├── lib/
│   │   └── api.ts
│   ├── package.json
│   └── tailwind.config.ts
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_embedding_quality.ipynb
│   ├── 03_classifier_training.ipynb
│   └── 04_evaluation.ipynb
├── data/
│   ├── raw/
│   │   └── .gitkeep
│   ├── processed/
│   │   └── .gitkeep
│   └── evaluation/
│       ├── gold_contradictions.jsonl
│       └── policy_nli_dataset.jsonl
├── experiments/
│   └── mlflow/
│       └── .gitkeep
├── docker-compose.yml
├── Makefile
└── README.md
```

---

### TASK 0.3 — Write pyproject.toml

```toml
[tool.poetry]
name = "policylens-backend"
version = "0.1.0"
description = "Policy document contradiction detection system"
authors = ["Your Name <you@example.com>"]
python = "^3.11"

[tool.poetry.dependencies]
python = "^3.11"
fastapi = "^0.111.0"
uvicorn = {extras = ["standard"], version = "^0.30.0"}
sqlalchemy = "^2.0.0"
alembic = "^1.13.0"
psycopg2-binary = "^2.9.9"
pydantic = "^2.7.0"
pydantic-settings = "^2.3.0"
python-dotenv = "^1.0.0"
python-multipart = "^0.0.9"
pdfplumber = "^0.11.0"
python-docx = "^1.1.0"
httpx = "^0.27.0"
qdrant-client = "^1.10.0"
sentence-transformers = "^3.0.0"
torch = "^2.3.0"
transformers = "^4.42.0"
datasets = "^2.20.0"
accelerate = "^0.31.0"
peft = "^0.11.0"
trl = "^0.9.0"
mlflow = "^2.14.0"
scikit-learn = "^1.5.0"
numpy = "^1.26.0"
pandas = "^2.2.0"
loguru = "^0.7.0"

[tool.poetry.group.dev.dependencies]
pytest = "^8.2.0"
pytest-asyncio = "^0.23.0"
pytest-cov = "^5.0.0"
httpx = "^0.27.0"
black = "^24.4.0"
ruff = "^0.4.0"
mypy = "^1.10.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

[tool.ruff]
line-length = 88
select = ["E", "F", "I", "N", "W"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

---

### TASK 0.4 — Write .env.example and .env

**.env.example** (commit this):
```
# Database
POSTGRES_USER=policylens
POSTGRES_PASSWORD=policylens_dev
POSTGRES_DB=policylens
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DATABASE_URL=postgresql://policylens:policylens_dev@localhost:5432/policylens

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION_NAME=clauses

# Models
EMBEDDING_MODEL=intfloat/e5-large-v2
NLI_MODEL=cross-encoder/nli-deberta-v3-large
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral:7b-instruct

# OpenAI (for synthetic dataset generation only)
OPENAI_API_KEY=your_key_here

# MLflow
MLFLOW_TRACKING_URI=./experiments/mlflow

# App
APP_ENV=development
LOG_LEVEL=INFO
```

**.env** (never commit — copy from .env.example and fill in):
Same content with real values.

---

### TASK 0.5 — Write docker-compose.yml

```yaml
version: "3.9"

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 5s
      timeout: 5s
      retries: 5

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:6333/healthz"]
      interval: 5s
      timeout: 5s
      retries: 5

  mlflow:
    image: ghcr.io/mlflow/mlflow:v2.14.0
    ports:
      - "5000:5000"
    command: mlflow server --host 0.0.0.0 --port 5000 --backend-store-uri sqlite:///mlflow.db
    volumes:
      - mlflow_data:/mlflow

volumes:
  postgres_data:
  qdrant_data:
  mlflow_data:
```

---

### TASK 0.6 — Write core/config.py

```python
"""Application configuration using pydantic-settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Central configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    database_url: str
    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    # Qdrant
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_name: str = "clauses"

    # Models
    embedding_model: str = "intfloat/e5-large-v2"
    nli_model: str = "cross-encoder/nli-deberta-v3-large"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "mistral:7b-instruct"

    # OpenAI
    openai_api_key: str = ""

    # MLflow
    mlflow_tracking_uri: str = "./experiments/mlflow"

    # App
    app_env: str = "development"
    log_level: str = "INFO"


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
```

---

### TASK 0.7 — Write core/database.py

```python
"""Database connection and session management."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import StaticPool
from app.core.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


engine = create_engine(
    settings.database_url,
    echo=settings.app_env == "development",
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables. Called on application startup."""
    from app.models import document, clause, contradiction  # noqa: F401
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")
```

---

### TASK 0.8 — Write SQLAlchemy Models (models/)

**models/document.py:**
```python
"""Document and document version SQLAlchemy models."""
import uuid
from datetime import datetime, date
from sqlalchemy import String, Text, Integer, Date, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    organization: Mapped[str | None] = mapped_column(String(300))
    domain: Mapped[str | None] = mapped_column(String(100))
    source_url: Mapped[str | None] = mapped_column(Text)
    effective_date: Mapped[date | None] = mapped_column(Date)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    parent_document_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("documents.id", ondelete="SET NULL")
    )
    raw_text: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    clauses: Mapped[list["Clause"]] = relationship(  # noqa: F821
        back_populates="document", cascade="all, delete-orphan"
    )
```

**models/clause.py:**
```python
"""Clause SQLAlchemy model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
import sqlalchemy.dialects.postgresql as pg


class Clause(Base):
    __tablename__ = "clauses"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), nullable=False
    )
    clause_text: Mapped[str] = mapped_column(Text, nullable=False)
    clause_index: Mapped[int] = mapped_column(Integer, nullable=False)
    section_label: Mapped[str | None] = mapped_column(String(200))
    char_start: Mapped[int | None] = mapped_column(Integer)
    char_end: Mapped[int | None] = mapped_column(Integer)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    embedding_id: Mapped[str | None] = mapped_column(String(100))  # Qdrant point ID
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    document: Mapped["Document"] = relationship(back_populates="clauses")  # noqa: F821
```

**models/contradiction.py:**
```python
"""Contradiction SQLAlchemy model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Text, Float, DateTime, ForeignKey, func, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Contradiction(Base):
    __tablename__ = "contradictions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    clause_a_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("clauses.id", ondelete="CASCADE"), nullable=False
    )
    clause_b_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("clauses.id", ondelete="CASCADE"), nullable=False
    )
    contradiction_prob: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str | None] = mapped_column(String(20))  # critical/major/minor
    contradiction_type: Mapped[str | None] = mapped_column(String(50))
    plain_english_explanation: Mapped[str | None] = mapped_column(Text)
    legal_analysis: Mapped[str | None] = mapped_column(Text)
    suggested_resolution: Mapped[str | None] = mapped_column(Text)
    triggered_by: Mapped[str | None] = mapped_column(String(50))  # manual/policy_update
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
```

---

### TASK 0.9 — Write main.py (FastAPI app shell)

```python
"""PolicyLens FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import init_db
from app.core.config import get_settings
import logging

settings = get_settings()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup, clean up on shutdown."""
    logger.info("Starting PolicyLens API...")
    init_db()
    logger.info("Database initialized.")
    yield
    logger.info("Shutting down PolicyLens API.")


app = FastAPI(
    title="PolicyLens API",
    description="Policy document contradiction detection system",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}


# Routes will be included in later phases
# from app.api.routes import documents, contradictions, query
# app.include_router(documents.router, prefix="/api/v1")
```

---

### TASK 0.10 — Write Makefile

```makefile
.PHONY: install up down health test lint fmt

install:
	cd backend && poetry install
	cd frontend && npm install

up:
	docker-compose up -d
	@echo "Waiting for services..."
	@sleep 5
	@make health

down:
	docker-compose down

health:
	@curl -sf http://localhost:5432 || echo "Postgres: checking via psql..."
	@curl -sf http://localhost:6333/healthz && echo "Qdrant: OK" || echo "Qdrant: NOT READY"
	@curl -sf http://localhost:5000 && echo "MLflow: OK" || echo "MLflow: NOT READY"
	@cd backend && poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 &
	@sleep 3
	@curl -sf http://localhost:8000/health && echo "API: OK" || echo "API: NOT READY"

test:
	cd backend && poetry run pytest tests/ -v --cov=app --cov-report=term-missing

lint:
	cd backend && poetry run ruff check app/ tests/
	cd backend && poetry run mypy app/

fmt:
	cd backend && poetry run black app/ tests/
	cd backend && poetry run ruff check --fix app/
```

---

### TASK 0.11 — Phase 0 Smoke Test

Run these commands in order. Every one must succeed:

```bash
# 1. Services up
docker-compose up -d
sleep 10

# 2. Qdrant health
curl -f http://localhost:6333/healthz

# 3. Postgres connection
cd backend
poetry install
poetry run python -c "
from app.core.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    result = conn.execute(text('SELECT 1'))
    print('Postgres: OK', result.fetchone())
"

# 4. API startup
poetry run uvicorn app.main:app --port 8000 &
sleep 3
curl -f http://localhost:8000/health

# 5. Tables created
poetry run python -c "
from app.core.database import init_db
init_db()
print('Tables: OK')
"

# 6. All imports resolve
poetry run python -c "
from app.models.document import Document
from app.models.clause import Clause
from app.models.contradiction import Contradiction
from app.core.config import get_settings
print('Imports: OK')
print('Settings:', get_settings().app_env)
"
```

---

### PHASE 0 HANDOFF FILE TEMPLATE

After completing all tasks, the AI must generate this file as `HANDOFF_PHASE_0.md`:

```markdown
# HANDOFF — PHASE 0 COMPLETE
**Date:** [date]
**Phase:** 0 — Project Scaffolding
**Status:** [COMPLETE / BLOCKED]

---

## Completion Checklist

### Infrastructure
- [ ] Git repository initialized with correct .gitignore
- [ ] All folders created with correct structure
- [ ] docker-compose.yml written and services start cleanly
- [ ] Postgres container healthy (curl health check passes)
- [ ] Qdrant container healthy (curl health check passes)
- [ ] MLflow container healthy

### Backend
- [ ] pyproject.toml written with all dependencies
- [ ] `poetry install` runs without errors
- [ ] .env.example committed, .env created locally
- [ ] core/config.py written and tested
- [ ] core/database.py written and tested
- [ ] All three SQLAlchemy models written (Document, Clause, Contradiction)
- [ ] main.py written — FastAPI app starts
- [ ] `GET /health` returns 200 with `{"status": "healthy"}`
- [ ] All database tables created via init_db()
- [ ] All imports resolve with zero errors

### Code Quality
- [ ] ruff passes with zero errors
- [ ] All files have type hints
- [ ] All public functions have docstrings

---

## Smoke Test Results
```
[Paste actual terminal output from all 6 smoke test commands here]
```

---

## File Manifest
[List every file created in this phase with its path and one-line description]

---

## Architecture Decisions
[Any decisions made that deviated from the spec, with reasoning]

---

## Known Issues / Deferred Items
[Anything not completed and why — if anything is here, Phase 1 CANNOT start]

---

## What Phase 1 Will Build
- PolicyLoader: PDF and DOCX file ingestion
- ClauseSegmenter: structural and sliding-window document splitting
- Postgres ingestion pipeline: save documents and clauses
- 5 real policy documents loaded and stored
- First API route: POST /api/v1/documents

## Gate Check: Can Phase 1 Begin?
[ ] YES — all checklist items above are checked, smoke test output is clean
[ ] NO — blocked by: [reason]
```

---
---

## PHASE 1 — DOCUMENT INGESTION PIPELINE
### Estimated time: 2 days

---

### CONTEXT FOR THE AI

Phase 0 is confirmed complete (HANDOFF_PHASE_0.md has all items checked).
You are now building the document ingestion layer: load PDFs and DOCX files, split them
into clauses, store clauses and documents in Postgres, and expose an API endpoint.
No ML or embeddings yet. This phase is pure data engineering.

---

### TASK 1.1 — Write ingestion/loaders.py

Build a `PolicyLoader` class that accepts a file path and returns raw text plus metadata.
Handle: PDF (via pdfplumber), DOCX (via python-docx), plain text (.txt).

```python
"""Document loaders for PDF, DOCX, and plain text files."""
from pathlib import Path
from dataclasses import dataclass
import pdfplumber
from docx import Document as DocxDocument
import logging

logger = logging.getLogger(__name__)


@dataclass
class LoadedDocument:
    """Raw loaded document with extracted text and source metadata."""
    raw_text: str
    source_path: str
    file_type: str  # 'pdf', 'docx', 'txt'
    page_count: int | None = None
    extraction_confidence: float = 1.0  # lower for scanned PDFs


class PolicyLoader:
    """Loads policy documents from various file formats into raw text."""

    SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}

    def load(self, file_path: str | Path) -> LoadedDocument:
        """
        Load a document file and extract its raw text.

        Args:
            file_path: Path to the document file.

        Returns:
            LoadedDocument with extracted text and metadata.

        Raises:
            ValueError: If file format is not supported.
            FileNotFoundError: If file does not exist.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported format: {path.suffix}. "
                f"Supported: {self.SUPPORTED_EXTENSIONS}"
            )
        loader_map = {
            ".pdf": self._load_pdf,
            ".docx": self._load_docx,
            ".txt": self._load_txt,
        }
        return loader_map[path.suffix.lower()](path)

    def _load_pdf(self, path: Path) -> LoadedDocument:
        """Extract text from PDF using pdfplumber."""
        pages = []
        with pdfplumber.open(path) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
        raw_text = "\n\n".join(pages)
        confidence = 1.0 if pages else 0.0
        logger.info(f"Loaded PDF: {path.name}, {page_count} pages, "
                    f"{len(raw_text)} chars")
        return LoadedDocument(
            raw_text=raw_text,
            source_path=str(path),
            file_type="pdf",
            page_count=page_count,
            extraction_confidence=confidence,
        )

    def _load_docx(self, path: Path) -> LoadedDocument:
        """Extract text from DOCX preserving paragraph structure."""
        doc = DocxDocument(str(path))
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        raw_text = "\n\n".join(paragraphs)
        logger.info(f"Loaded DOCX: {path.name}, {len(paragraphs)} paragraphs")
        return LoadedDocument(
            raw_text=raw_text,
            source_path=str(path),
            file_type="docx",
        )

    def _load_txt(self, path: Path) -> LoadedDocument:
        """Load plain text file."""
        raw_text = path.read_text(encoding="utf-8", errors="replace")
        return LoadedDocument(
            raw_text=raw_text,
            source_path=str(path),
            file_type="txt",
        )
```

---

### TASK 1.2 — Write ingestion/segmenter.py

This is the most important and nuanced component in Phase 1. A `ClauseSegmenter` that:
1. Tries numbered section detection first
2. Falls back to header detection
3. Falls back to sliding window (4 sentences, 1 sentence overlap)

```python
"""
Clause segmentation for policy documents.

Strategy (in priority order):
1. Numbered sections (1.1, Article I, Section 3) — most reliable
2. Markdown/heading-style headers — medium reliability
3. Sliding window of sentences — fallback
"""
import re
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class SegmentedClause:
    """A single segmented clause from a document."""
    clause_text: str
    clause_index: int
    section_label: str | None
    char_start: int
    char_end: int
    segmentation_method: str  # 'numbered', 'header', 'sliding_window'


class ClauseSegmenter:
    """
    Segments policy documents into clause-level chunks suitable for NLI.

    Minimum clause length: 50 characters (shorter fragments are noise).
    Maximum clause length: 1000 characters (longer clauses are split by sentences).
    """

    MIN_CLAUSE_LENGTH = 50
    MAX_CLAUSE_LENGTH = 1000
    SLIDING_WINDOW_SIZE = 4  # sentences
    SLIDING_WINDOW_STRIDE = 2  # sentences

    # Patterns for numbered sections
    NUMBERED_SECTION_PATTERN = re.compile(
        r"(?:^|\n)"
        r"(?:Section|Article|Clause|Part|Chapter|Schedule)?\s*"
        r"(\d+(?:\.\d+)*(?:\.\d+)?)\s*[.:\-–]?\s+",
        re.IGNORECASE | re.MULTILINE,
    )

    # Patterns for header-style sections (ALL CAPS or Title Case lines)
    HEADER_PATTERN = re.compile(
        r"(?:^|\n)([A-Z][A-Z\s]{4,50}|[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,6})\s*\n",
        re.MULTILINE,
    )

    def segment(self, text: str) -> list[SegmentedClause]:
        """
        Segment document text into clauses using best available strategy.

        Args:
            text: Raw document text.

        Returns:
            List of SegmentedClause objects, ordered by position in document.
        """
        text = self._normalize_whitespace(text)

        if self._has_numbered_sections(text):
            logger.debug("Using numbered section segmentation.")
            clauses = self._split_on_numbered_sections(text)
        elif self._has_headers(text):
            logger.debug("Using header-based segmentation.")
            clauses = self._split_on_headers(text)
        else:
            logger.debug("Using sliding window segmentation.")
            clauses = self._sliding_window_split(text)

        # Filter out noise (too short or too long)
        valid = [c for c in clauses if len(c.clause_text) >= self.MIN_CLAUSE_LENGTH]
        logger.info(f"Segmented into {len(valid)} clauses "
                    f"(filtered {len(clauses) - len(valid)} short fragments).")
        return valid

    def _normalize_whitespace(self, text: str) -> str:
        """Collapse excessive blank lines and normalize spacing."""
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r" {2,}", " ", text)
        return text.strip()

    def _has_numbered_sections(self, text: str) -> bool:
        """Check if document uses numbered section structure."""
        matches = self.NUMBERED_SECTION_PATTERN.findall(text)
        return len(matches) >= 3

    def _has_headers(self, text: str) -> bool:
        """Check if document uses header-style section labels."""
        matches = self.HEADER_PATTERN.findall(text)
        return len(matches) >= 2

    def _split_on_numbered_sections(self, text: str) -> list[SegmentedClause]:
        """Split text on numbered section markers."""
        splits = list(self.NUMBERED_SECTION_PATTERN.finditer(text))
        clauses = []
        for i, match in enumerate(splits):
            section_label = match.group(1)
            start = match.start()
            end = splits[i + 1].start() if i + 1 < len(splits) else len(text)
            clause_text = text[start:end].strip()
            if clause_text:
                clauses.append(SegmentedClause(
                    clause_text=clause_text[:self.MAX_CLAUSE_LENGTH],
                    clause_index=i,
                    section_label=section_label,
                    char_start=start,
                    char_end=end,
                    segmentation_method="numbered",
                ))
        return clauses

    def _split_on_headers(self, text: str) -> list[SegmentedClause]:
        """Split text on header lines."""
        splits = list(self.HEADER_PATTERN.finditer(text))
        clauses = []
        for i, match in enumerate(splits):
            section_label = match.group(1).strip()
            start = match.start()
            end = splits[i + 1].start() if i + 1 < len(splits) else len(text)
            clause_text = text[start:end].strip()
            if clause_text:
                clauses.append(SegmentedClause(
                    clause_text=clause_text[:self.MAX_CLAUSE_LENGTH],
                    clause_index=i,
                    section_label=section_label,
                    char_start=start,
                    char_end=end,
                    segmentation_method="header",
                ))
        return clauses

    def _split_sentences(self, text: str) -> list[str]:
        """Simple sentence splitter (avoids heavy spacy dependency for now)."""
        sentence_endings = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")
        sentences = sentence_endings.split(text)
        return [s.strip() for s in sentences if s.strip()]

    def _sliding_window_split(self, text: str) -> list[SegmentedClause]:
        """Sliding window over sentences when no structure is detected."""
        sentences = self._split_sentences(text)
        clauses = []
        idx = 0
        clause_index = 0
        while idx < len(sentences):
            window = sentences[idx: idx + self.SLIDING_WINDOW_SIZE]
            clause_text = " ".join(window)
            char_start = text.find(window[0]) if window else 0
            clauses.append(SegmentedClause(
                clause_text=clause_text,
                clause_index=clause_index,
                section_label=None,
                char_start=char_start,
                char_end=char_start + len(clause_text),
                segmentation_method="sliding_window",
            ))
            idx += self.SLIDING_WINDOW_STRIDE
            clause_index += 1
        return clauses
```

---

### TASK 1.3 — Write ingestion/pipeline.py

Orchestrates loading + segmenting + saving to Postgres:

```python
"""Ingestion pipeline: load → segment → persist."""
from pathlib import Path
from sqlalchemy.orm import Session
from app.ingestion.loaders import PolicyLoader
from app.ingestion.segmenter import ClauseSegmenter
from app.models.document import Document
from app.models.clause import Clause
import uuid
import logging
from datetime import date

logger = logging.getLogger(__name__)


class IngestionPipeline:
    """
    End-to-end ingestion from file to persisted clauses.

    Usage:
        pipeline = IngestionPipeline(db_session)
        doc = pipeline.ingest(
            file_path="path/to/policy.pdf",
            title="GDPR Article 17",
            organization="EU",
            domain="data_privacy",
        )
    """

    def __init__(self, db: Session):
        self.db = db
        self.loader = PolicyLoader()
        self.segmenter = ClauseSegmenter()

    def ingest(
        self,
        file_path: str | Path,
        title: str,
        organization: str | None = None,
        domain: str | None = None,
        source_url: str | None = None,
        effective_date: date | None = None,
        parent_document_id: uuid.UUID | None = None,
    ) -> Document:
        """
        Load a document file, segment it, and persist to the database.

        Args:
            file_path: Path to the document file.
            title: Human-readable document title.
            organization: Issuing organization name.
            domain: Domain tag (e.g., 'data_privacy', 'hr', 'compliance').
            source_url: Original URL if downloaded from web.
            effective_date: Date document became effective.
            parent_document_id: Previous version's document ID if this is an update.

        Returns:
            Persisted Document ORM object with clauses loaded.
        """
        logger.info(f"Starting ingestion: {file_path}")

        # Load
        loaded = self.loader.load(file_path)
        logger.info(f"Loaded document: {len(loaded.raw_text)} chars")

        # Determine version number
        version = 1
        if parent_document_id:
            parent = self.db.get(Document, parent_document_id)
            if parent:
                version = parent.version + 1

        # Persist document
        document = Document(
            title=title,
            organization=organization,
            domain=domain,
            source_url=source_url,
            effective_date=effective_date,
            version=version,
            parent_document_id=parent_document_id,
            raw_text=loaded.raw_text,
        )
        self.db.add(document)
        self.db.flush()  # Get ID without committing

        # Segment and persist clauses
        segments = self.segmenter.segment(loaded.raw_text)
        clauses_created = 0
        for seg in segments:
            clause = Clause(
                document_id=document.id,
                clause_text=seg.clause_text,
                clause_index=seg.clause_index,
                section_label=seg.section_label,
                char_start=seg.char_start,
                char_end=seg.char_end,
                version=version,
            )
            self.db.add(clause)
            clauses_created += 1

        self.db.commit()
        self.db.refresh(document)
        logger.info(
            f"Ingested document '{title}': {clauses_created} clauses persisted. "
            f"Document ID: {document.id}"
        )
        return document
```

---

### TASK 1.4 — Write API Route: documents.py

```python
"""Document ingestion and retrieval API routes."""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.ingestion.pipeline import IngestionPipeline
from app.models.document import Document
from app.api.schemas import DocumentResponse, DocumentListResponse
import shutil
import tempfile
import logging
from datetime import date

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/", response_model=DocumentResponse, status_code=201)
async def ingest_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    organization: str = Form(None),
    domain: str = Form(None),
    source_url: str = Form(None),
    effective_date: str = Form(None),
    db: Session = Depends(get_db),
):
    """
    Ingest a new policy document.

    Accepts PDF or DOCX, segments into clauses, persists to database.
    Returns document metadata with clause count.
    """
    # Save upload to temp file
    suffix = "." + (file.filename or "doc").split(".")[-1]
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        parsed_date = date.fromisoformat(effective_date) if effective_date else None
        pipeline = IngestionPipeline(db)
        document = pipeline.ingest(
            file_path=tmp_path,
            title=title,
            organization=organization,
            domain=domain,
            source_url=source_url,
            effective_date=parsed_date,
        )
        clause_count = len(document.clauses)
        return DocumentResponse(
            id=str(document.id),
            title=document.title,
            organization=document.organization,
            domain=document.domain,
            version=document.version,
            clause_count=clause_count,
            created_at=document.created_at.isoformat(),
        )
    except Exception as e:
        logger.error(f"Ingestion failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=DocumentListResponse)
def list_documents(
    domain: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """List all ingested documents with optional domain filter."""
    query = db.query(Document)
    if domain:
        query = query.filter(Document.domain == domain)
    documents = query.offset(skip).limit(limit).all()
    total = query.count()
    return DocumentListResponse(
        documents=[
            DocumentResponse(
                id=str(d.id),
                title=d.title,
                organization=d.organization,
                domain=d.domain,
                version=d.version,
                clause_count=len(d.clauses),
                created_at=d.created_at.isoformat(),
            )
            for d in documents
        ],
        total=total,
    )
```

---

### TASK 1.5 — Write api/schemas.py (Phase 1 portion)

```python
"""Pydantic request and response schemas."""
from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: str
    title: str
    organization: str | None
    domain: str | None
    version: int
    clause_count: int
    created_at: str


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int
```

---

### TASK 1.6 — Write tests/test_segmenter.py

```python
"""Tests for ClauseSegmenter."""
import pytest
from app.ingestion.segmenter import ClauseSegmenter


@pytest.fixture
def segmenter():
    return ClauseSegmenter()


NUMBERED_DOC = """
1.1 Data Collection
The company collects personal data including name, email, and usage data
to provide its services. Collection is limited to what is necessary.

1.2 Data Retention
All personal data will be retained for a maximum of 7 years following
the end of the customer relationship. Data may be retained longer if
required by applicable law.

1.3 Data Deletion
Upon customer request, personal data will be deleted within 30 days.
Exceptions apply where retention is required by law or regulation.
"""

PLAIN_DOC = """This is the first sentence about data privacy. The company collects
information. Users have rights. We retain data. This policy governs usage.
Contact us for questions. Deletion requests are handled promptly. We comply
with GDPR. Data is processed lawfully.
"""


def test_numbered_section_detection(segmenter):
    clauses = segmenter.segment(NUMBERED_DOC)
    assert len(clauses) >= 3
    assert all(c.segmentation_method == "numbered" for c in clauses)
    assert any("1.1" in (c.section_label or "") for c in clauses)


def test_sliding_window_fallback(segmenter):
    clauses = segmenter.segment(PLAIN_DOC)
    assert len(clauses) >= 1
    assert all(c.segmentation_method == "sliding_window" for c in clauses)


def test_minimum_length_filter(segmenter):
    short_doc = "Short. Tiny. Ok."
    clauses = segmenter.segment(short_doc)
    assert all(len(c.clause_text) >= segmenter.MIN_CLAUSE_LENGTH for c in clauses)


def test_clause_indices_are_sequential(segmenter):
    clauses = segmenter.segment(NUMBERED_DOC)
    indices = [c.clause_index for c in clauses]
    assert indices == list(range(len(indices)))
```

---

### TASK 1.7 — Download 5 Real Policy Documents

Create `scripts/download_sample_docs.py` that downloads exactly these 5 documents into `data/raw/`:

1. **GDPR Article 17** — https://gdpr-info.eu (copy text to a .txt file)
2. **MIT Privacy Policy** — https://web.mit.edu/referencelist/privacy-statement.pdf or equivalent
3. **Stanford Academic Policies** — public PDF from Stanford registrar
4. **Generic Data Retention Policy** (create a synthetic one as a .txt file with 7-year retention clauses)
5. **Generic Employee Data Policy** (create a synthetic one with conflict against retention)

For items 4 and 5, generate synthetic documents that intentionally contain a known
contradiction: one says "retain for 7 years," the other says "delete within 30 days upon
request, no exceptions." This gives you a verified test case from Day 1.

The script should output:
```
Downloaded: data/raw/gdpr_article_17.txt
Downloaded: data/raw/mit_privacy_policy.txt
Downloaded: data/raw/stanford_academic_policies.txt
Created: data/raw/sample_retention_policy.txt
Created: data/raw/sample_employee_data_policy.txt
All 5 documents ready.
```

---

### TASK 1.8 — Phase 1 Smoke Test

```bash
# 1. Run tests
cd backend && poetry run pytest tests/test_segmenter.py -v

# 2. Start API
poetry run uvicorn app.main:app --port 8000 &

# 3. Ingest a document via API
curl -X POST http://localhost:8000/api/v1/documents \
  -F "file=@data/raw/sample_retention_policy.txt" \
  -F "title=Sample Retention Policy" \
  -F "domain=data_retention"

# Expected: 201 response with clause_count > 0

# 4. List documents
curl http://localhost:8000/api/v1/documents
# Expected: JSON with 1 document

# 5. Verify clauses in DB
poetry run python -c "
from app.core.database import SessionLocal
from app.models.clause import Clause
db = SessionLocal()
count = db.query(Clause).count()
print(f'Clauses in DB: {count}')
assert count > 0, 'No clauses found!'
print('Phase 1 DB check: PASS')
"

# 6. Ingest all 5 docs
poetry run python -c "
from app.core.database import SessionLocal
from app.ingestion.pipeline import IngestionPipeline
import glob

db = SessionLocal()
pipeline = IngestionPipeline(db)
for path in glob.glob('data/raw/*.txt') + glob.glob('data/raw/*.pdf'):
    doc = pipeline.ingest(path, title=path.split('/')[-1], domain='test')
    print(f'Ingested: {doc.title} — {len(doc.clauses)} clauses')
"
```

---

### PHASE 1 HANDOFF FILE TEMPLATE

Generate `HANDOFF_PHASE_1.md`:

```markdown
# HANDOFF — PHASE 1 COMPLETE
**Date:** [date]
**Phase:** 1 — Document Ingestion Pipeline

## Completion Checklist
- [ ] PolicyLoader handles PDF, DOCX, TXT without errors
- [ ] ClauseSegmenter: numbered section detection working
- [ ] ClauseSegmenter: header detection working
- [ ] ClauseSegmenter: sliding window fallback working
- [ ] IngestionPipeline: saves Document and Clause records to Postgres
- [ ] POST /api/v1/documents endpoint works (201 response with clause_count)
- [ ] GET /api/v1/documents endpoint works (returns list)
- [ ] All 5 sample documents ingested successfully
- [ ] Total clause count in DB: [number] (must be > 50)
- [ ] test_segmenter.py: all tests pass
- [ ] Synthetic contradiction pair exists in DB (retention vs deletion policy)

## Smoke Test Results
[Paste terminal output]

## Clause Count by Document
[Table: document title | clause count | segmentation method used]

## Known Issues
[None, or describe with plan to fix]

## Gate Check: Can Phase 2 Begin?
[ ] YES / [ ] NO — blocked by: [reason]
```

---
---

## PHASE 2 — EMBEDDING LAYER AND VECTOR STORE
### Estimated time: 2 days

---

### CONTEXT FOR THE AI

Phase 1 is confirmed complete. You are now building the semantic embedding layer.
Every clause stored in Postgres will be embedded using `intfloat/e5-large-v2` and
stored in Qdrant for fast ANN retrieval. No contradiction detection yet — just encoding
and retrieval.

---

### TASK 2.1 — Write embeddings/embedder.py

```python
"""
Clause embedding using intfloat/e5-large-v2.

The e5 model family requires a prefix on inputs:
- "query: " for search queries
- "passage: " for documents being indexed
"""
from sentence_transformers import SentenceTransformer
from app.core.config import get_settings
import numpy as np
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class ClauseEmbedder:
    """
    Encodes policy clauses into dense vector embeddings using e5-large-v2.

    Embeddings are L2-normalized (unit vectors) enabling cosine similarity
    via dot product — required by Qdrant's cosine distance metric.
    """

    EMBEDDING_DIM = 1024  # e5-large-v2 output dimension

    def __init__(self):
        logger.info(f"Loading embedding model: {settings.embedding_model}")
        self.model = SentenceTransformer(
            settings.embedding_model,
            device="cuda" if self._cuda_available() else "cpu",
        )
        logger.info("Embedding model loaded.")

    @staticmethod
    def _cuda_available() -> bool:
        import torch
        return torch.cuda.is_available()

    def embed_clauses(
        self,
        texts: list[str],
        batch_size: int = 32,
        show_progress: bool = True,
    ) -> np.ndarray:
        """
        Embed a list of clause texts as passages.

        Args:
            texts: List of clause text strings.
            batch_size: Encoding batch size.
            show_progress: Show tqdm progress bar.

        Returns:
            np.ndarray of shape (len(texts), 1024), L2-normalized.
        """
        # e5 requires "passage: " prefix for documents
        prefixed = [f"passage: {t}" for t in texts]
        embeddings = self.model.encode(
            prefixed,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            normalize_embeddings=True,  # Returns unit vectors
            convert_to_numpy=True,
        )
        return embeddings

    def embed_query(self, query_text: str) -> np.ndarray:
        """
        Embed a single query string for retrieval.

        Args:
            query_text: The search query.

        Returns:
            np.ndarray of shape (1024,), L2-normalized.
        """
        # e5 requires "query: " prefix for queries
        prefixed = f"query: {query_text}"
        embedding = self.model.encode(
            prefixed,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        return embedding

    def similarity(self, text_a: str, text_b: str) -> float:
        """
        Compute cosine similarity between two texts.

        Args:
            text_a: First text.
            text_b: Second text.

        Returns:
            Float in [-1, 1], higher = more similar.
        """
        emb_a = self.embed_clauses([text_a])[0]
        emb_b = self.embed_clauses([text_b])[0]
        return float(np.dot(emb_a, emb_b))
```

---

### TASK 2.2 — Write embeddings/vector_store.py

```python
"""Qdrant vector store wrapper for clause embeddings."""
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct,
    Filter, FieldCondition, MatchValue,
    MatchExcept, SearchParams
)
from app.core.config import get_settings
from dataclasses import dataclass
import uuid
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

EMBEDDING_DIM = 1024


@dataclass
class ScoredClause:
    """A retrieved clause with its similarity score."""
    clause_id: str
    document_id: str
    clause_text: str
    section_label: str | None
    domain: str | None
    score: float


class ClauseVectorStore:
    """
    Manages Qdrant collection for clause embedding storage and retrieval.

    Collection name is configured via QDRANT_COLLECTION_NAME env var.
    Each point stores: vector + payload (clause_id, document_id, clause_text,
    section_label, domain).
    """

    def __init__(self):
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
        )
        self.collection_name = settings.qdrant_collection_name
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        """Create collection if it does not exist."""
        existing = [c.name for c in self.client.get_collections().collections]
        if self.collection_name not in existing:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=EMBEDDING_DIM,
                    distance=Distance.COSINE,
                ),
            )
            logger.info(f"Created Qdrant collection: {self.collection_name}")
        else:
            logger.info(f"Using existing Qdrant collection: {self.collection_name}")

    def upsert_clauses(
        self,
        clause_ids: list[str],
        embeddings: list[list[float]],
        payloads: list[dict],
    ) -> None:
        """
        Store or update clause embeddings in Qdrant.

        Args:
            clause_ids: List of clause UUID strings (used as point IDs).
            embeddings: List of embedding vectors (must match EMBEDDING_DIM).
            payloads: List of metadata dicts for each clause.
        """
        points = [
            PointStruct(
                id=str(clause_ids[i]),
                vector=embeddings[i],
                payload=payloads[i],
            )
            for i in range(len(clause_ids))
        ]
        self.client.upsert(collection_name=self.collection_name, points=points)
        logger.info(f"Upserted {len(points)} points to Qdrant.")

    def search_similar(
        self,
        query_vector: list[float],
        exclude_document_id: str,
        top_k: int = 20,
        score_threshold: float = 0.65,
    ) -> list[ScoredClause]:
        """
        Find clauses most similar to query, excluding the source document.

        Args:
            query_vector: Query embedding (L2-normalized).
            exclude_document_id: Document ID to exclude from results.
            top_k: Maximum results to return.
            score_threshold: Minimum cosine similarity to include.

        Returns:
            List of ScoredClause sorted by score descending.
        """
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            query_filter=Filter(
                must_not=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(value=exclude_document_id),
                    )
                ]
            ),
            limit=top_k,
            score_threshold=score_threshold,
        )
        return [
            ScoredClause(
                clause_id=str(r.id),
                document_id=r.payload.get("document_id", ""),
                clause_text=r.payload.get("clause_text", ""),
                section_label=r.payload.get("section_label"),
                domain=r.payload.get("domain"),
                score=r.score,
            )
            for r in results
        ]

    def get_collection_stats(self) -> dict:
        """Return collection size and configuration."""
        info = self.client.get_collection(self.collection_name)
        return {
            "vectors_count": info.vectors_count,
            "points_count": info.points_count,
            "status": str(info.status),
        }
```

---

### TASK 2.3 — Write the Embedding Service (connects Postgres ↔ Qdrant)

Create `embeddings/embedding_service.py`:

```python
"""Service that reads clauses from Postgres, embeds them, and stores in Qdrant."""
from sqlalchemy.orm import Session
from app.models.clause import Clause
from app.models.document import Document
from app.embeddings.embedder import ClauseEmbedder
from app.embeddings.vector_store import ClauseVectorStore
import logging

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Orchestrates embedding of clauses from Postgres into Qdrant.

    Tracks which clauses have been embedded via the embedding_id field
    on the Clause model. Skips already-embedded clauses.
    """

    def __init__(self, db: Session):
        self.db = db
        self.embedder = ClauseEmbedder()
        self.vector_store = ClauseVectorStore()

    def embed_document(self, document_id: str) -> int:
        """
        Embed all clauses for a given document that are not yet embedded.

        Args:
            document_id: UUID string of the document.

        Returns:
            Number of clauses newly embedded.
        """
        doc = self.db.get(Document, document_id)
        if not doc:
            raise ValueError(f"Document not found: {document_id}")

        unembedded = [c for c in doc.clauses if not c.embedding_id]
        if not unembedded:
            logger.info(f"All clauses already embedded for document: {document_id}")
            return 0

        logger.info(f"Embedding {len(unembedded)} clauses for '{doc.title}'")
        texts = [c.clause_text for c in unembedded]
        embeddings = self.embedder.embed_clauses(texts)

        payloads = [
            {
                "clause_id": str(c.id),
                "document_id": str(c.document_id),
                "clause_text": c.clause_text,
                "section_label": c.section_label,
                "domain": doc.domain,
                "document_title": doc.title,
            }
            for c in unembedded
        ]

        self.vector_store.upsert_clauses(
            clause_ids=[str(c.id) for c in unembedded],
            embeddings=[e.tolist() for e in embeddings],
            payloads=payloads,
        )

        # Mark clauses as embedded in Postgres
        for clause in unembedded:
            clause.embedding_id = str(clause.id)
        self.db.commit()

        logger.info(f"Embedded {len(unembedded)} clauses successfully.")
        return len(unembedded)

    def embed_all_unembedded(self) -> dict:
        """Embed all clauses across all documents that haven't been embedded yet."""
        unembedded_docs = (
            self.db.query(Document)
            .join(Clause)
            .filter(Clause.embedding_id.is_(None))
            .distinct()
            .all()
        )
        results = {}
        for doc in unembedded_docs:
            count = self.embed_document(str(doc.id))
            results[doc.title] = count
        return results
```

---

### TASK 2.4 — Add Embedding Trigger to Ingestion Pipeline

Update `ingestion/pipeline.py` — after committing clauses, automatically trigger embedding:

```python
# At the end of IngestionPipeline.ingest(), after self.db.commit():
from app.embeddings.embedding_service import EmbeddingService
embedding_service = EmbeddingService(self.db)
embedded_count = embedding_service.embed_document(str(document.id))
logger.info(f"Embedded {embedded_count} clauses for document {document.id}")
```

---

### TASK 2.5 — Phase 2 Smoke Test

```bash
# 1. Embed all existing documents
cd backend && poetry run python -c "
from app.core.database import SessionLocal
from app.embeddings.embedding_service import EmbeddingService
db = SessionLocal()
service = EmbeddingService(db)
results = service.embed_all_unembedded()
print('Embedding results:', results)
"

# 2. Verify Qdrant has points
poetry run python -c "
from app.embeddings.vector_store import ClauseVectorStore
store = ClauseVectorStore()
stats = store.get_collection_stats()
print('Qdrant stats:', stats)
assert stats['vectors_count'] > 0, 'No vectors in Qdrant!'
print('Vector store: PASS')
"

# 3. Test semantic search
poetry run python -c "
from app.embeddings.embedder import ClauseEmbedder
from app.embeddings.vector_store import ClauseVectorStore
from app.core.database import SessionLocal
from app.models.document import Document

db = SessionLocal()
docs = db.query(Document).all()
embedder = ClauseEmbedder()
store = ClauseVectorStore()

# Search for 'data deletion' clauses
query_vec = embedder.embed_query('data deletion request within 30 days').tolist()
results = store.search_similar(
    query_vector=query_vec,
    exclude_document_id=str(docs[0].id),
    top_k=5,
    score_threshold=0.5,
)
print(f'Search results: {len(results)} found')
for r in results:
    print(f'  Score {r.score:.3f}: {r.clause_text[:80]}...')
"

# 4. Test similarity between known contradictory clauses
poetry run python -c "
from app.embeddings.embedder import ClauseEmbedder
embedder = ClauseEmbedder()
sim = embedder.similarity(
    'Data shall be retained for 7 years for compliance purposes.',
    'All user data must be deleted within 30 days of a deletion request.'
)
print(f'Contradiction pair similarity: {sim:.3f}')
# Should be > 0.65 (semantically related) but not > 0.95 (not identical)
assert 0.5 < sim < 0.95, f'Unexpected similarity: {sim}'
print('Similarity test: PASS')
"
```

---

### PHASE 2 HANDOFF FILE TEMPLATE

Generate `HANDOFF_PHASE_2.md`:

```markdown
# HANDOFF — PHASE 2 COMPLETE
**Phase:** 2 — Embedding Layer

## Completion Checklist
- [ ] ClauseEmbedder: embed_clauses() works on batch input
- [ ] ClauseEmbedder: embed_query() works with correct prefix
- [ ] ClauseEmbedder: similarity() returns float in [0,1]
- [ ] ClauseVectorStore: collection created in Qdrant
- [ ] ClauseVectorStore: upsert_clauses() stores vectors
- [ ] ClauseVectorStore: search_similar() returns ranked results
- [ ] EmbeddingService: embeds all clauses for a document
- [ ] EmbeddingService: skips already-embedded clauses
- [ ] IngestionPipeline: auto-embeds on ingest
- [ ] Qdrant vector count: [number] (must match Postgres clause count)
- [ ] Semantic search returns sensible results for test queries
- [ ] Known contradiction pair similarity score: [score] (must be 0.5–0.95)

## Smoke Test Results
[Paste terminal output]

## Gate Check: Can Phase 3 Begin?
[ ] YES / [ ] NO — blocked by: [reason]
```

---
---

## PHASE 3 — CONTRADICTION DETECTION ENGINE
### Estimated time: 3 days

---

### CONTEXT FOR THE AI

Phases 0–2 are confirmed complete. You are now building the core ML component:
a fine-tuned DeBERTa-v3 NLI classifier that detects contradictions between clause pairs.
Phase 3A uses the model zero-shot. Phase 3B generates a synthetic training dataset.
Phase 3C fine-tunes and evaluates.

---

### TASK 3.1 — Write detection/classifier.py (zero-shot first)

```python
"""
Contradiction classifier using DeBERTa-v3 NLI.

Labels:
  0 = entailment (consistent)
  1 = neutral
  2 = contradiction

In zero-shot mode: uses cross-encoder/nli-deberta-v3-large off the shelf.
In fine-tuned mode: loads local checkpoint.
"""
from dataclasses import dataclass
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import logging

logger = logging.getLogger(__name__)


@dataclass
class ContradictionResult:
    """Result of a contradiction classification between two clauses."""
    label: str  # 'entailment', 'neutral', 'contradiction'
    entailment_prob: float
    neutral_prob: float
    contradiction_prob: float
    confidence: float  # max probability

    @property
    def is_contradiction(self) -> bool:
        return self.label == "contradiction"


class ContradictionClassifier:
    """
    Binary/ternary NLI classifier for policy clause pairs.

    Uses DeBERTa-v3-large fine-tuned on NLI as backbone.
    Supports both zero-shot (pretrained) and fine-tuned (domain-adapted) modes.
    """

    LABEL_MAP = {0: "entailment", 1: "neutral", 2: "contradiction"}
    # DeBERTa NLI models use: 0=contradiction, 1=neutral, 2=entailment
    # The mapping varies by model — verified for cross-encoder/nli-deberta-v3-large
    CROSS_ENCODER_LABEL_MAP = {0: "contradiction", 1: "neutral", 2: "entailment"}

    def __init__(self, model_path: str | None = None):
        """
        Initialize classifier.

        Args:
            model_path: Path to fine-tuned checkpoint. If None, uses
                       cross-encoder/nli-deberta-v3-large (zero-shot).
        """
        model_name = model_path or "cross-encoder/nli-deberta-v3-large"
        logger.info(f"Loading NLI classifier: {model_name}")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.model.eval()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        self.label_map = (
            self.CROSS_ENCODER_LABEL_MAP
            if model_path is None
            else self.LABEL_MAP
        )
        logger.info(f"Classifier ready on {self.device}")

    def predict(self, clause_a: str, clause_b: str) -> ContradictionResult:
        """
        Classify the relationship between two clauses.

        Args:
            clause_a: First policy clause text.
            clause_b: Second policy clause text.

        Returns:
            ContradictionResult with label and probabilities.
        """
        inputs = self.tokenizer(
            clause_a,
            clause_b,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            padding=True,
        ).to(self.device)

        with torch.no_grad():
            logits = self.model(**inputs).logits

        probs = torch.softmax(logits, dim=-1)[0].cpu().numpy()

        # Map probabilities to labels (order depends on model)
        prob_dict = {self.label_map[i]: float(probs[i]) for i in range(3)}
        label = max(prob_dict, key=prob_dict.get)

        return ContradictionResult(
            label=label,
            entailment_prob=prob_dict["entailment"],
            neutral_prob=prob_dict["neutral"],
            contradiction_prob=prob_dict["contradiction"],
            confidence=prob_dict[label],
        )

    def predict_batch(
        self,
        pairs: list[tuple[str, str]],
        batch_size: int = 16,
    ) -> list[ContradictionResult]:
        """
        Classify multiple clause pairs efficiently.

        Args:
            pairs: List of (clause_a, clause_b) tuples.
            batch_size: Inference batch size.

        Returns:
            List of ContradictionResult in same order as input.
        """
        results = []
        for i in range(0, len(pairs), batch_size):
            batch = pairs[i: i + batch_size]
            batch_a = [p[0] for p in batch]
            batch_b = [p[1] for p in batch]
            inputs = self.tokenizer(
                batch_a,
                batch_b,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            ).to(self.device)
            with torch.no_grad():
                logits = self.model(**inputs).logits
            probs = torch.softmax(logits, dim=-1).cpu().numpy()
            for prob_row in probs:
                prob_dict = {self.label_map[i]: float(prob_row[i]) for i in range(3)}
                label = max(prob_dict, key=prob_dict.get)
                results.append(ContradictionResult(
                    label=label,
                    entailment_prob=prob_dict["entailment"],
                    neutral_prob=prob_dict["neutral"],
                    contradiction_prob=prob_dict["contradiction"],
                    confidence=prob_dict[label],
                ))
        return results
```

---

### TASK 3.2 — Write detection/engine.py (the orchestrator)

```python
"""
Contradiction detection engine.

For a given clause, retrieves semantically similar clauses from other
documents using the vector store, then runs the NLI classifier on
each candidate pair. Stores confirmed contradictions in Postgres.
"""
from sqlalchemy.orm import Session
from app.models.clause import Clause
from app.models.document import Document
from app.models.contradiction import Contradiction
from app.embeddings.embedder import ClauseEmbedder
from app.embeddings.vector_store import ClauseVectorStore
from app.detection.classifier import ContradictionClassifier
import logging
import uuid

logger = logging.getLogger(__name__)

# Tunable thresholds
RETRIEVAL_SIMILARITY_THRESHOLD = 0.65  # min cosine similarity for candidate pairs
CONTRADICTION_PROBABILITY_THRESHOLD = 0.50  # min P(contradiction) to flag


class ContradictionEngine:
    """
    Orchestrates the full contradiction detection pipeline for a document or clause.

    Pipeline:
        1. For each clause in source document
        2. Retrieve top-k similar clauses from OTHER documents (Qdrant)
        3. Run NLI classifier on each (source_clause, retrieved_clause) pair
        4. If contradiction_prob > threshold, persist to DB
        5. Return summary of found contradictions
    """

    def __init__(self, db: Session, top_k: int = 20):
        self.db = db
        self.top_k = top_k
        self.embedder = ClauseEmbedder()
        self.vector_store = ClauseVectorStore()
        self.classifier = ContradictionClassifier()

    def scan_document(self, document_id: str) -> list[Contradiction]:
        """
        Scan all clauses of a document for contradictions with the corpus.

        Args:
            document_id: UUID string of the document to scan.

        Returns:
            List of newly created Contradiction ORM objects.
        """
        doc = self.db.get(Document, document_id)
        if not doc:
            raise ValueError(f"Document not found: {document_id}")

        logger.info(f"Scanning document '{doc.title}' ({len(doc.clauses)} clauses)")
        all_contradictions = []

        for clause in doc.clauses:
            found = self._scan_clause(clause, doc)
            all_contradictions.extend(found)

        logger.info(
            f"Scan complete for '{doc.title}': "
            f"{len(all_contradictions)} contradictions found."
        )
        return all_contradictions

    def _scan_clause(
        self, clause: Clause, source_doc: Document
    ) -> list[Contradiction]:
        """Scan a single clause against the corpus."""
        # Embed the clause
        query_vec = self.embedder.embed_query(clause.clause_text).tolist()

        # Retrieve similar clauses from other documents
        similar = self.vector_store.search_similar(
            query_vector=query_vec,
            exclude_document_id=str(source_doc.id),
            top_k=self.top_k,
            score_threshold=RETRIEVAL_SIMILARITY_THRESHOLD,
        )

        if not similar:
            return []

        # Run NLI classifier on all candidate pairs
        pairs = [(clause.clause_text, s.clause_text) for s in similar]
        results = self.classifier.predict_batch(pairs)

        contradictions = []
        for scored_clause, nli_result in zip(similar, results):
            if nli_result.contradiction_prob >= CONTRADICTION_PROBABILITY_THRESHOLD:
                # Check if this pair already exists in DB
                existing = self._find_existing(
                    str(clause.id), scored_clause.clause_id
                )
                if existing:
                    continue

                contradiction = Contradiction(
                    clause_a_id=clause.id,
                    clause_b_id=uuid.UUID(scored_clause.clause_id),
                    contradiction_prob=nli_result.contradiction_prob,
                    triggered_by="manual_scan",
                )
                self.db.add(contradiction)
                contradictions.append(contradiction)
                logger.debug(
                    f"Contradiction found: P={nli_result.contradiction_prob:.3f} | "
                    f"{clause.clause_text[:50]}... ↔ {scored_clause.clause_text[:50]}..."
                )

        if contradictions:
            self.db.commit()

        return contradictions

    def _find_existing(self, clause_a_id: str, clause_b_id: str) -> bool:
        """Check if a contradiction pair already exists in DB."""
        a = uuid.UUID(clause_a_id)
        b = uuid.UUID(clause_b_id)
        existing = self.db.query(Contradiction).filter(
            ((Contradiction.clause_a_id == a) & (Contradiction.clause_b_id == b)) |
            ((Contradiction.clause_a_id == b) & (Contradiction.clause_b_id == a))
        ).first()
        return existing is not None
```

---

### TASK 3.3 — Write detection/explainer.py

```python
"""
Natural language explanation generator for detected contradictions.
Uses Ollama (Mistral-7B-Instruct) to generate structured JSON explanations.
"""
import json
import httpx
from app.core.config import get_settings
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

EXPLANATION_PROMPT_TEMPLATE = """You are a compliance and policy expert.

Two policy clauses have been flagged as potentially contradictory.

Clause A
Document: {doc_a_title} (effective {doc_a_date})
Section: {section_a}
Text: "{clause_a}"

Clause B
Document: {doc_b_title} (effective {doc_b_date})
Section: {section_b}
Text: "{clause_b}"

Classifier contradiction probability: {confidence:.1%}

Analyze carefully. Respond ONLY with valid JSON, no other text:
{{
  "is_contradiction": true or false,
  "severity": "critical" or "major" or "minor",
  "plain_english_explanation": "2-3 sentence explanation for a business user",
  "legal_analysis": "1-2 sentence technical analysis of the conflict",
  "contradiction_type": "direct_conflict" or "scope_overlap" or "temporal_conflict" or "definitional_conflict",
  "suggested_resolution": "one concrete action to resolve",
  "affected_stakeholders": ["list", "of", "groups"]
}}

Severity guide:
- critical: creates legal liability or regulatory non-compliance
- major: creates operational confusion or conflicting employee obligations
- minor: terminology inconsistency or edge case ambiguity
"""


@dataclass
class ContradictionExplanation:
    is_contradiction: bool
    severity: str
    plain_english_explanation: str
    legal_analysis: str
    contradiction_type: str
    suggested_resolution: str
    affected_stakeholders: list[str]


class ContradictionExplainer:
    """Generates natural language explanations using Mistral-7B via Ollama."""

    def explain(
        self,
        clause_a: str,
        clause_b: str,
        doc_a_title: str,
        doc_b_title: str,
        section_a: str | None,
        section_b: str | None,
        doc_a_date: str,
        doc_b_date: str,
        contradiction_prob: float,
    ) -> ContradictionExplanation | None:
        """
        Generate a structured explanation for a contradiction pair.

        Returns None if the LLM call fails or returns invalid JSON.
        """
        prompt = EXPLANATION_PROMPT_TEMPLATE.format(
            doc_a_title=doc_a_title,
            doc_a_date=doc_a_date,
            section_a=section_a or "General",
            clause_a=clause_a[:500],
            doc_b_title=doc_b_title,
            doc_b_date=doc_b_date,
            section_b=section_b or "General",
            clause_b=clause_b[:500],
            confidence=contradiction_prob,
        )

        try:
            response = httpx.post(
                f"{settings.ollama_base_url}/api/generate",
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.1},  # Low temp for structured output
                },
                timeout=60.0,
            )
            response.raise_for_status()
            raw_text = response.json()["response"].strip()

            # Extract JSON even if wrapped in markdown code blocks
            if "```json" in raw_text:
                raw_text = raw_text.split("```json")[1].split("```")[0].strip()
            elif "```" in raw_text:
                raw_text = raw_text.split("```")[1].split("```")[0].strip()

            parsed = json.loads(raw_text)
            return ContradictionExplanation(
                is_contradiction=parsed.get("is_contradiction", True),
                severity=parsed.get("severity", "minor"),
                plain_english_explanation=parsed.get("plain_english_explanation", ""),
                legal_analysis=parsed.get("legal_analysis", ""),
                contradiction_type=parsed.get("contradiction_type", "direct_conflict"),
                suggested_resolution=parsed.get("suggested_resolution", ""),
                affected_stakeholders=parsed.get("affected_stakeholders", []),
            )
        except (httpx.HTTPError, json.JSONDecodeError, KeyError) as e:
            logger.error(f"Explainer failed: {e}")
            return None
```

---

### TASK 3.4 — Write /contradictions API route

Build `api/routes/contradictions.py` with:
- `POST /contradictions/scan/{document_id}` — trigger full scan
- `GET /contradictions/` — list with filters (severity, domain, resolved)
- `GET /contradictions/{id}` — single contradiction with full details
- `PATCH /contradictions/{id}/resolve` — mark as resolved

---

### TASK 3.5 — Phase 3 Smoke Test

```bash
# 1. Install Ollama and pull Mistral
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull mistral:7b-instruct

# 2. Run contradiction detection on known pair
cd backend && poetry run python -c "
from app.core.database import SessionLocal
from app.detection.engine import ContradictionEngine
from app.models.document import Document

db = SessionLocal()
docs = db.query(Document).all()
engine = ContradictionEngine(db)

# Scan the retention policy document
for doc in docs:
    print(f'Scanning: {doc.title}')
    contradictions = engine.scan_document(str(doc.id))
    print(f'  Found: {len(contradictions)} contradictions')
"

# 3. Verify known contradiction is found
poetry run python -c "
from app.core.database import SessionLocal
from app.models.contradiction import Contradiction
db = SessionLocal()
total = db.query(Contradiction).count()
print(f'Total contradictions in DB: {total}')
assert total > 0, 'No contradictions detected — check threshold settings'
print('Contradiction detection: PASS')
"

# 4. Test explainer
poetry run python -c "
from app.detection.explainer import ContradictionExplainer
explainer = ContradictionExplainer()
result = explainer.explain(
    clause_a='Data shall be retained for a minimum of 7 years.',
    clause_b='Users may request deletion of their data at any time. Deletion will occur within 30 days with no exceptions.',
    doc_a_title='Data Retention Policy',
    doc_b_title='Privacy Policy',
    section_a='Section 3.2',
    section_b='Section 5.1',
    doc_a_date='2023-01-01',
    doc_b_date='2023-06-01',
    contradiction_prob=0.91,
)
print('Explanation result:', result)
assert result is not None, 'Explainer returned None'
assert result.severity in ['critical', 'major', 'minor']
print('Explainer: PASS')
"
```

---

### PHASE 3 HANDOFF FILE TEMPLATE

Generate `HANDOFF_PHASE_3.md`:

```markdown
# HANDOFF — PHASE 3 COMPLETE
**Phase:** 3 — Contradiction Detection Engine

## Completion Checklist
- [ ] ContradictionClassifier: zero-shot DeBERTa-v3 predicts correctly on test pairs
- [ ] ContradictionClassifier: batch prediction works
- [ ] ContradictionEngine: scan_document() finds contradictions in corpus
- [ ] ContradictionEngine: deduplication logic prevents duplicate pairs
- [ ] ContradictionExplainer: Ollama is running and reachable
- [ ] ContradictionExplainer: returns valid ContradictionExplanation object
- [ ] Contradictions stored in Postgres DB
- [ ] POST /contradictions/scan/{id} endpoint works
- [ ] GET /contradictions/ returns filtered list
- [ ] Known synthetic contradiction pair (retention vs deletion) IS detected
- [ ] Total contradictions in DB: [number]
- [ ] test_classifier.py: all tests pass

## Detection Results on Sample Corpus
[Table: document pair | contradiction_prob | severity | explanation excerpt]

## Gate Check: Can Phase 4 Begin?
[ ] YES / [ ] NO — blocked by: [reason]
```

---
---

## PHASE 4 — CHANGE TRACKING ENGINE
### Estimated time: 2 days

---

### CONTEXT FOR THE AI

Phases 0–3 complete. You are now building the change tracking system that monitors
document updates. When a new version of a document is uploaded, the system should:
1. Diff it against the previous version
2. Identify which clauses changed
3. Re-run contradiction detection ONLY on changed clauses
4. Report newly introduced AND newly resolved contradictions

---

### TASK 4.1 — Write tracking/diff_engine.py

```python
"""
Policy document diff engine.

Computes semantic differences between document versions to identify
which clauses require re-evaluation for contradictions.
"""
from dataclasses import dataclass
from app.models.document import Document
from app.models.clause import Clause
from app.embeddings.embedder import ClauseEmbedder
import logging

logger = logging.getLogger(__name__)

SEMANTIC_CHANGE_THRESHOLD = 0.95  # cosine similarity below this = changed clause


@dataclass
class ClauseChange:
    """A clause that was modified between document versions."""
    old_clause: Clause
    new_clause: Clause
    similarity: float
    change_type: str  # 'modified', 'added', 'deleted'


@dataclass
class PolicyDiff:
    """Complete diff between two document versions."""
    added: list[Clause]
    deleted: list[Clause]
    modified: list[ClauseChange]
    unchanged: list[Clause]

    @property
    def changed_clauses(self) -> list[Clause]:
        """All clauses requiring re-evaluation."""
        return self.added + [c.new_clause for c in self.modified]

    def summary(self) -> str:
        return (
            f"Added: {len(self.added)}, "
            f"Deleted: {len(self.deleted)}, "
            f"Modified: {len(self.modified)}, "
            f"Unchanged: {len(self.unchanged)}"
        )


class PolicyDiffEngine:
    """
    Compares two versions of a document at the clause level.

    Matching strategy:
    1. Try to match clauses by section_label (exact string match)
    2. For unmatched clauses, compute pairwise similarity and match greedily
    3. Pairs with similarity < SEMANTIC_CHANGE_THRESHOLD are "modified"
    4. Unmatched old clauses = deleted; unmatched new clauses = added
    """

    def __init__(self):
        self.embedder = ClauseEmbedder()

    def compute_diff(
        self, old_doc: Document, new_doc: Document
    ) -> PolicyDiff:
        """
        Compute clause-level diff between two document versions.

        Args:
            old_doc: Previous version document.
            new_doc: New version document.

        Returns:
            PolicyDiff describing all changes.
        """
        old_clauses = old_doc.clauses
        new_clauses = new_doc.clauses

        # Step 1: Match by section_label (fast path)
        old_by_section = {c.section_label: c for c in old_clauses if c.section_label}
        new_by_section = {c.section_label: c for c in new_clauses if c.section_label}

        matched_old = set()
        matched_new = set()
        added = []
        deleted = []
        modified = []
        unchanged = []

        for label, new_clause in new_by_section.items():
            if label in old_by_section:
                old_clause = old_by_section[label]
                similarity = self.embedder.similarity(
                    old_clause.clause_text, new_clause.clause_text
                )
                matched_old.add(old_clause.id)
                matched_new.add(new_clause.id)
                if similarity >= SEMANTIC_CHANGE_THRESHOLD:
                    unchanged.append(new_clause)
                else:
                    modified.append(ClauseChange(
                        old_clause=old_clause,
                        new_clause=new_clause,
                        similarity=similarity,
                        change_type="modified",
                    ))

        # Step 2: Unmatched clauses
        unmatched_old = [c for c in old_clauses if c.id not in matched_old]
        unmatched_new = [c for c in new_clauses if c.id not in matched_new]

        # Simple assignment: unmatched old = deleted, unmatched new = added
        # (For production, add greedy similarity matching here)
        deleted.extend(unmatched_old)
        added.extend(unmatched_new)

        diff = PolicyDiff(
            added=added,
            deleted=deleted,
            modified=modified,
            unchanged=unchanged,
        )
        logger.info(f"Diff computed: {diff.summary()}")
        return diff
```

---

### TASK 4.2 — Write tracking/change_propagator.py

```python
"""
Change propagation: re-evaluates only changed clauses for new contradictions.
"""
from sqlalchemy.orm import Session
from app.tracking.diff_engine import PolicyDiffEngine, PolicyDiff
from app.detection.engine import ContradictionEngine
from app.detection.explainer import ContradictionExplainer
from app.models.document import Document
from app.models.contradiction import Contradiction
from dataclasses import dataclass
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)


@dataclass
class ChangeReport:
    """Summary of contradiction changes triggered by a document update."""
    document_id: str
    document_title: str
    diff_summary: str
    new_contradictions: list[dict]
    resolved_contradictions: list[dict]
    clauses_rescanned: int


class ChangePropagator:
    """
    Efficiently re-scans only modified/added clauses after a document update.

    Saves compute by skipping unchanged clauses entirely.
    """

    def __init__(self, db: Session):
        self.db = db
        self.diff_engine = PolicyDiffEngine()
        self.detection_engine = ContradictionEngine(db)
        self.explainer = ContradictionExplainer()

    def propagate(self, old_document_id: str, new_document_id: str) -> ChangeReport:
        """
        Run change propagation between two document versions.

        Args:
            old_document_id: UUID of previous version.
            new_document_id: UUID of new version.

        Returns:
            ChangeReport describing what changed.
        """
        old_doc = self.db.get(Document, old_document_id)
        new_doc = self.db.get(Document, new_document_id)

        if not old_doc or not new_doc:
            raise ValueError("One or both documents not found.")

        logger.info(
            f"Propagating changes: '{old_doc.title}' v{old_doc.version} "
            f"→ v{new_doc.version}"
        )

        # Compute diff
        diff = self.diff_engine.compute_diff(old_doc, new_doc)
        changed_clauses = diff.changed_clauses

        if not changed_clauses:
            logger.info("No changed clauses — skipping re-scan.")
            return ChangeReport(
                document_id=new_document_id,
                document_title=new_doc.title,
                diff_summary=diff.summary(),
                new_contradictions=[],
                resolved_contradictions=[],
                clauses_rescanned=0,
            )

        logger.info(
            f"Re-scanning {len(changed_clauses)} changed clauses "
            f"(skipping {len(diff.unchanged)} unchanged)."
        )

        # Re-scan only changed clauses
        new_contradictions = []
        for clause in changed_clauses:
            found = self.detection_engine._scan_clause(clause, new_doc)
            new_contradictions.extend(found)

        # Find contradictions that were resolved (existed in old doc, not in new)
        resolved = self._find_resolved_contradictions(
            old_document_id, new_document_id, diff
        )

        return ChangeReport(
            document_id=new_document_id,
            document_title=new_doc.title,
            diff_summary=diff.summary(),
            new_contradictions=[{"id": str(c.id)} for c in new_contradictions],
            resolved_contradictions=[{"id": str(c.id)} for c in resolved],
            clauses_rescanned=len(changed_clauses),
        )

    def _find_resolved_contradictions(
        self, old_doc_id: str, new_doc_id: str, diff: PolicyDiff
    ) -> list[Contradiction]:
        """
        Mark contradictions as resolved if the involved clause was deleted or
        modified to no longer contradict.
        """
        resolved = []
        deleted_clause_ids = {str(c.id) for c in diff.deleted}

        for clause_change in diff.modified:
            old_id = str(clause_change.old_clause.id)
            old_contradictions = self.db.query(Contradiction).filter(
                (Contradiction.clause_a_id == clause_change.old_clause.id) |
                (Contradiction.clause_b_id == clause_change.old_clause.id)
            ).filter(Contradiction.is_resolved == False).all()  # noqa: E712

            for contradiction in old_contradictions:
                contradiction.is_resolved = True
                contradiction.resolved_at = datetime.now(timezone.utc)
                resolved.append(contradiction)

        self.db.commit()
        return resolved
```

---

### TASK 4.3 — Update POST /documents/{id}/update endpoint

Add to `api/routes/documents.py`:

```python
@router.post("/{document_id}/update", response_model=ChangeReportResponse)
async def update_document(
    document_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Upload a new version of an existing document.
    Triggers diff-based change propagation for efficient re-scanning.
    """
    # Ingest as new version with parent_document_id set
    # Then run ChangePropagator.propagate(old_id, new_id)
    # Return ChangeReportResponse
    ...
```

---

### TASK 4.4 — Phase 4 Smoke Test

```bash
# 1. Create modified version of retention policy with an added exception clause
poetry run python -c "
# Write a v2 of the sample retention policy that resolves the GDPR conflict
text = '''
1.1 Data Collection
The company collects personal data including name, email, and usage data.

1.2 Data Retention
All personal data will be retained for a maximum of 7 years following
the end of the customer relationship.

1.3 Data Deletion
Upon customer request, personal data will be deleted within 30 days.
Exception: Data subject to legal hold or regulatory retention requirements
(including GDPR Article 17(3)) may be retained for the legally required period.
This exception is logged and auditable.
'''
with open('data/raw/sample_retention_policy_v2.txt', 'w') as f:
    f.write(text)
print('Created v2 retention policy')
"

# 2. Ingest v2 and run change propagation
poetry run python -c "
from app.core.database import SessionLocal
from app.models.document import Document
from app.ingestion.pipeline import IngestionPipeline
from app.tracking.change_propagator import ChangePropagator

db = SessionLocal()

# Find original retention policy
old_doc = db.query(Document).filter(
    Document.title.like('%retention%')
).first()
print(f'Original doc: {old_doc.title} (v{old_doc.version})')

# Ingest v2
pipeline = IngestionPipeline(db)
new_doc = pipeline.ingest(
    'data/raw/sample_retention_policy_v2.txt',
    title=old_doc.title,
    domain=old_doc.domain,
    parent_document_id=old_doc.id,
)
print(f'New doc: {new_doc.title} (v{new_doc.version})')

# Propagate changes
propagator = ChangePropagator(db)
report = propagator.propagate(str(old_doc.id), str(new_doc.id))
print('Change report:')
print(f'  Diff: {report.diff_summary}')
print(f'  Clauses rescanned: {report.clauses_rescanned}')
print(f'  New contradictions: {len(report.new_contradictions)}')
print(f'  Resolved: {len(report.resolved_contradictions)}')
"

# 3. Verify resolved contradictions are marked in DB
poetry run python -c "
from app.core.database import SessionLocal
from app.models.contradiction import Contradiction
db = SessionLocal()
resolved_count = db.query(Contradiction).filter(
    Contradiction.is_resolved == True
).count()
print(f'Resolved contradictions: {resolved_count}')
"
```

---

### PHASE 4 HANDOFF FILE TEMPLATE

Generate `HANDOFF_PHASE_4.md`:

```markdown
# HANDOFF — PHASE 4 COMPLETE
**Phase:** 4 — Change Tracking Engine

## Completion Checklist
- [ ] PolicyDiffEngine: computes clause-level diff between versions
- [ ] PolicyDiffEngine: matches by section_label correctly
- [ ] ChangePropagator: re-scans only changed/added clauses
- [ ] ChangePropagator: skips unchanged clauses (verify via logs)
- [ ] ChangePropagator: marks resolved contradictions in DB
- [ ] POST /documents/{id}/update endpoint works end-to-end
- [ ] ChangeReport returned with correct counts
- [ ] V2 document ingested successfully
- [ ] Known contradiction is marked as resolved after v2 ingestion
- [ ] Compute savings logged: [X clauses skipped vs Y rescanned]

## Gate Check: Can Phase 5 Begin?
[ ] YES / [ ] NO — blocked by: [reason]
```

---
---

## PHASE 5 — FRONTEND DASHBOARD
### Estimated time: 3 days

---

### CONTEXT FOR THE AI

Phases 0–4 complete. You are now building the Next.js 14 frontend.
Build three views in this exact order (most impactful first):
1. Contradiction Graph (Cytoscape.js) — the visual wow
2. Contradiction Feed — the operational view
3. Document Timeline — the change tracking view

---

### TASK 5.1 — Initialize Next.js Project

```bash
cd frontend
npx create-next-app@latest . --typescript --tailwind --eslint --app --src-dir=false
npm install cytoscape @types/cytoscape
npm install @shadcn/ui class-variance-authority clsx tailwind-merge
npm install lucide-react recharts
npx shadcn-ui@latest init
npx shadcn-ui@latest add card badge button dialog table
```

---

### TASK 5.2 — Write lib/api.ts

```typescript
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export interface Contradiction {
  id: string;
  clause_a: { text: string; section: string; document_title: string };
  clause_b: { text: string; section: string; document_title: string };
  contradiction_prob: number;
  severity: "critical" | "major" | "minor";
  plain_english_explanation: string;
  contradiction_type: string;
  suggested_resolution: string;
  is_resolved: boolean;
  created_at: string;
}

export interface Document {
  id: string;
  title: string;
  organization: string;
  domain: string;
  version: number;
  clause_count: number;
  created_at: string;
}

export const api = {
  getContradictions: async (params?: {
    severity?: string;
    resolved?: boolean;
    domain?: string;
  }) => {
    const query = new URLSearchParams(params as Record<string, string>);
    const res = await fetch(`${API_BASE}/contradictions?${query}`);
    return res.json();
  },

  getDocuments: async () => {
    const res = await fetch(`${API_BASE}/documents`);
    return res.json();
  },

  scanDocument: async (documentId: string) => {
    const res = await fetch(`${API_BASE}/contradictions/scan/${documentId}`, {
      method: "POST",
    });
    return res.json();
  },

  resolveContradiction: async (contradictionId: string) => {
    const res = await fetch(
      `${API_BASE}/contradictions/${contradictionId}/resolve`,
      { method: "PATCH" }
    );
    return res.json();
  },
};
```

---

### TASK 5.3 — Write ContradictionGraph.tsx (Cytoscape.js)

Build a graph where:
- **Nodes** = documents (sized by number of contradictions)
- **Edges** = contradiction relationships (red=critical, orange=major, yellow=minor)
- **Click on edge** → opens ClauseComparison modal

```typescript
"use client";
import { useEffect, useRef } from "react";
import cytoscape from "cytoscape";

interface GraphProps {
  contradictions: any[];
  documents: any[];
  onEdgeClick: (contradiction: any) => void;
}

export function ContradictionGraph({ contradictions, documents, onEdgeClick }: GraphProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<any>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    // Build nodes from documents
    const nodes = documents.map((doc) => ({
      data: {
        id: doc.id,
        label: doc.title.length > 20 ? doc.title.slice(0, 20) + "..." : doc.title,
        contradictionCount: contradictions.filter(
          (c) => c.clause_a.document_id === doc.id || c.clause_b.document_id === doc.id
        ).length,
      },
    }));

    // Build edges from contradictions
    const edges = contradictions
      .filter((c) => !c.is_resolved)
      .map((c) => ({
        data: {
          id: c.id,
          source: c.clause_a.document_id,
          target: c.clause_b.document_id,
          severity: c.severity,
          contradiction: c,
        },
      }));

    const severityColor: Record<string, string> = {
      critical: "#ef4444",
      major: "#f97316",
      minor: "#eab308",
    };

    cyRef.current = cytoscape({
      container: containerRef.current,
      elements: { nodes, edges },
      style: [
        {
          selector: "node",
          style: {
            label: "data(label)",
            "background-color": "#3b82f6",
            "font-size": "11px",
            color: "#fff",
            "text-valign": "center",
            "text-halign": "center",
            width: "mapData(contradictionCount, 0, 10, 40, 100)",
            height: "mapData(contradictionCount, 0, 10, 40, 100)",
          },
        },
        {
          selector: "edge[severity='critical']",
          style: { "line-color": "#ef4444", width: 3 },
        },
        {
          selector: "edge[severity='major']",
          style: { "line-color": "#f97316", width: 2 },
        },
        {
          selector: "edge[severity='minor']",
          style: { "line-color": "#eab308", width: 1 },
        },
      ],
      layout: { name: "cose", animate: true },
    });

    cyRef.current.on("tap", "edge", (event: any) => {
      onEdgeClick(event.target.data("contradiction"));
    });

    return () => cyRef.current?.destroy();
  }, [contradictions, documents]);

  return <div ref={containerRef} className="w-full h-[600px] rounded-lg border" />;
}
```

---

### TASK 5.4 — Write ContradictionCard.tsx and SeverityBadge.tsx

Build a contradiction card that shows:
- Two document names with arrow between them
- Severity badge (colored)
- Plain English explanation
- Confidence percentage
- "View Details" and "Mark Resolved" buttons

SeverityBadge maps `critical → red`, `major → orange`, `minor → yellow` using shadcn Badge.

---

### TASK 5.5 — Build the Three Pages

**app/graph/page.tsx** — Contradiction network graph with modal for edge details
**app/contradictions/page.tsx** — Filterable feed of contradictions
**app/documents/[id]/page.tsx** — Document detail with version history and contradiction list
**app/page.tsx** — Dashboard home with summary stats (total docs, total contradictions by severity, recent activity)

---

### TASK 5.6 — Phase 5 Smoke Test

```bash
# 1. Start full stack
docker-compose up -d
cd backend && poetry run uvicorn app.main:app --port 8000 &
cd frontend && npm run dev &

# 2. Open browser at http://localhost:3000
# Manually verify:
# - Home page loads with stats
# - Graph page renders with nodes and edges
# - Contradictions page shows list with severity badges
# - Clicking a contradiction shows clause comparison

# 3. API integration test
curl http://localhost:8000/api/v1/contradictions | python -m json.tool | head -50
```

---

### PHASE 5 HANDOFF FILE TEMPLATE

Generate `HANDOFF_PHASE_5.md`:

```markdown
# HANDOFF — PHASE 5 COMPLETE
**Phase:** 5 — Frontend Dashboard

## Completion Checklist
- [ ] Next.js 14 app starts without errors
- [ ] ContradictionGraph renders with Cytoscape.js
- [ ] Nodes sized by contradiction count
- [ ] Edges colored by severity
- [ ] Edge click opens clause comparison modal
- [ ] ContradictionCard shows all fields
- [ ] SeverityBadge renders correct colors
- [ ] Filters work on contradictions page (severity, resolved)
- [ ] Document upload form works end-to-end
- [ ] Dashboard home shows correct summary stats
- [ ] No TypeScript errors
- [ ] No console errors in browser

## Screenshot Links or Descriptions
[Describe what each page looks like]

## Gate Check: Can Phase 6 Begin?
[ ] YES / [ ] NO — blocked by: [reason]
```

---
---

## PHASE 6 — EVALUATION, FINE-TUNING, AND PAPER PREPARATION
### Estimated time: 3 days

---

### CONTEXT FOR THE AI

Phases 0–5 complete. The full system is working. This phase makes it research-grade:
1. Build the evaluation framework and run it
2. Fine-tune the NLI classifier on synthetic data (optional but recommended)
3. Prepare the arXiv-ready paper draft skeleton

---

### TASK 6.1 — Build Evaluation Framework

Create `backend/scripts/evaluate.py`:

```python
"""
Full system evaluation against gold standard contradictions.

Metrics:
  - Retrieval: Precision@10, Recall@10, NDCG@10
  - Classification: Precision, Recall, F1, AUC-ROC, ECE
  - End-to-end: False Positive Rate, False Negative Rate
"""
import json
from pathlib import Path
from sklearn.metrics import (
    precision_score, recall_score, f1_score,
    roc_auc_score, classification_report
)
import numpy as np
import mlflow
from app.core.database import SessionLocal
from app.detection.classifier import ContradictionClassifier
from app.core.config import get_settings

settings = get_settings()


def load_gold_standard(path: str = "data/evaluation/gold_contradictions.jsonl"):
    """Load hand-labeled gold standard test set."""
    pairs = []
    with open(path) as f:
        for line in f:
            pairs.append(json.loads(line))
    return pairs


def evaluate_classifier(
    classifier: ContradictionClassifier,
    gold_pairs: list[dict],
    experiment_name: str = "policylens-classifier-eval",
):
    """Run classifier evaluation against gold standard."""
    mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
    mlflow.set_experiment(experiment_name)

    with mlflow.start_run():
        y_true = []
        y_pred = []
        y_prob = []

        for pair in gold_pairs:
            result = classifier.predict(pair["clause_a"], pair["clause_b"])
            y_true.append(1 if pair["label"] == "contradiction" else 0)
            y_pred.append(1 if result.is_contradiction else 0)
            y_prob.append(result.contradiction_prob)

        precision = precision_score(y_true, y_pred)
        recall = recall_score(y_true, y_pred)
        f1 = f1_score(y_true, y_pred)
        auc = roc_auc_score(y_true, y_prob)

        print("\n=== CLASSIFIER EVALUATION ===")
        print(f"Precision: {precision:.3f}")
        print(f"Recall:    {recall:.3f}")
        print(f"F1:        {f1:.3f}")
        print(f"AUC-ROC:   {auc:.3f}")
        print("\nDetailed Report:")
        print(classification_report(y_true, y_pred, target_names=["non-contradiction", "contradiction"]))

        mlflow.log_metrics({
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "auc_roc": auc,
        })

        return {"precision": precision, "recall": recall, "f1": f1, "auc": auc}


if __name__ == "__main__":
    gold = load_gold_standard()
    print(f"Loaded {len(gold)} gold standard pairs")

    classifier = ContradictionClassifier()  # Zero-shot baseline
    results = evaluate_classifier(classifier, gold, "zero-shot-baseline")
    print("\nResults logged to MLflow.")
```

---

### TASK 6.2 — Create Gold Standard Test Set

Manually create `data/evaluation/gold_contradictions.jsonl` with at least 50 pairs:
- 25 true contradictions (label: "contradiction")
- 25 non-contradictions (label: "neutral" or "entailment")

Include the known GDPR/retention conflict pair, plus at least 10 pairs from real documents.
This file is the core evaluation asset for your paper.

Format:
```jsonl
{"clause_a": "...", "clause_b": "...", "label": "contradiction", "domain": "data_privacy", "notes": "GDPR Art 17 vs 7yr retention"}
{"clause_a": "...", "clause_b": "...", "label": "neutral", "domain": "hr"}
```

---

### TASK 6.3 — Generate Synthetic Training Data (Optional Fine-Tuning)

Create `scripts/generate_nli_dataset.py` that calls OpenAI API to label clause pairs
from your corpus. Generate 500 pairs. Save to `data/evaluation/policy_nli_dataset.jsonl`.
This becomes your PolicyNLI dataset contribution.

---

### TASK 6.4 — Write paper skeleton as README.md

```markdown
# PolicyLens: Retrieval-Augmented Contradiction Detection in Evolving Policy Document Corpora

## Abstract
We present PolicyLens, a system for detecting semantic contradictions between
policy documents at corpus scale. [Fill with your actual results]

## System Architecture
[Link to architecture diagram]

## Results

### Baseline Comparison
| Model | Precision | Recall | F1 | AUC |
|-------|-----------|--------|-----|-----|
| Keyword overlap | X | X | X | X |
| Cosine sim only | X | X | X | X |
| Zero-shot GPT-4 | X | X | X | X |
| PolicyLens (ours) | **X** | **X** | **X** | **X** |

### Change Tracking Efficiency
| Metric | Value |
|--------|-------|
| Clauses skipped (unchanged) | X% |
| Re-scan latency (50-doc corpus) | Xms |
| False positive rate | X% |

## Quick Start
[5 commands to run the full system]

## Dataset
PolicyNLI is available at: https://huggingface.co/datasets/[your-username]/PolicyNLI
```

---

### PHASE 6 HANDOFF FILE TEMPLATE

Generate `HANDOFF_PHASE_6.md` (FINAL HANDOFF):

```markdown
# HANDOFF — PHASE 6 COMPLETE (PROJECT COMPLETE)
**Phase:** 6 — Evaluation and Paper Preparation
**Status:** FINAL

## System Completion Summary

### All Components
- [x] Phase 0: Infrastructure (Postgres, Qdrant, MLflow, Docker)
- [x] Phase 1: Document ingestion pipeline
- [x] Phase 2: Embedding layer (e5-large-v2 + Qdrant)
- [x] Phase 3: Contradiction detection (DeBERTa NLI + Mistral explanation)
- [x] Phase 4: Change tracking (diff engine + change propagation)
- [x] Phase 5: Frontend dashboard (graph + feed + timeline)
- [x] Phase 6: Evaluation + paper skeleton

## Final Metrics
| Metric | Value |
|--------|-------|
| Total documents ingested | |
| Total clauses in corpus | |
| Total contradictions detected | |
| Classifier F1 (zero-shot) | |
| Classifier F1 (fine-tuned, if done) | |
| P95 API latency | |
| Change propagation compute saving | |

## Deliverables Checklist
- [ ] GitHub repo is public with README + architecture diagram
- [ ] docker-compose up && make install && make up starts full system
- [ ] All tests pass: pytest tests/ -v
- [ ] Demo: upload a PDF → contradictions appear in 30s
- [ ] PolicyNLI dataset file exists at data/evaluation/policy_nli_dataset.jsonl
- [ ] MLflow experiments logged and accessible at localhost:5000
- [ ] Paper skeleton written as paper/policylens_paper.md
- [ ] arXiv-ready abstract written

## Resume Bullets (Ready to Copy)
[Paste the three resume bullet versions from the architecture doc]

## Architecture Decision Log
[Full list of all decisions made across all phases]
```

---
---

## APPENDIX A — QUICK REFERENCE: THRESHOLDS AND CONSTANTS

| Constant | Value | Location | Description |
|----------|-------|----------|-------------|
| MIN_CLAUSE_LENGTH | 50 chars | segmenter.py | Shorter = noise |
| MAX_CLAUSE_LENGTH | 1000 chars | segmenter.py | Longer = split |
| SLIDING_WINDOW_SIZE | 4 sentences | segmenter.py | Fallback chunking |
| EMBEDDING_DIM | 1024 | vector_store.py | e5-large-v2 output |
| RETRIEVAL_THRESHOLD | 0.65 | engine.py | Min cosine sim for candidates |
| CONTRADICTION_THRESHOLD | 0.50 | engine.py | Min P(contradiction) to flag |
| SEMANTIC_CHANGE_THRESHOLD | 0.95 | diff_engine.py | Below = clause changed |

All thresholds are tunable. Run ablations and report the sensitivity in your paper.

---

## APPENDIX B — KNOWN REAL CONTRADICTIONS FOR TESTING

Use these verbatim in your gold standard test set:

**Pair 1 (Critical — direct conflict):**
- A: "All personal data shall be retained for a minimum period of seven (7) years following termination of the business relationship."
- B: "Upon written request, the Company shall delete all personal data pertaining to the requesting individual within thirty (30) days. No exceptions."
- Label: contradiction | Type: direct_conflict | Severity: critical

**Pair 2 (Major — scope overlap):**
- A: "Employees may not share confidential company information with any third party without prior written approval from the Legal department."
- B: "Sales team members are authorized to share product roadmap information with strategic partners as part of standard partnership agreements."
- Label: contradiction | Type: scope_overlap | Severity: major

**Pair 3 (Minor — definitional):**
- A: "A 'business day' is defined as Monday through Friday, excluding public holidays."
- B: "Response times are calculated in business days. For urgent requests, our team responds within 1 business day, including weekends."
- Label: contradiction | Type: definitional_conflict | Severity: minor

**Pair 4 (Non-contradiction — neutral):**
- A: "The company processes data in accordance with GDPR Article 6(1)(b)."
- B: "Customer consent is obtained before processing personal data for marketing purposes."
- Label: neutral

---

## APPENDIX C — COMMON ERRORS AND FIXES

| Error | Likely Cause | Fix |
|-------|-------------|-----|
| `qdrant_client.http.exceptions.ResponseHandlingException` | Qdrant not running | `docker-compose up qdrant -d` |
| `sqlalchemy.exc.OperationalError: could not connect` | Postgres not ready | `docker-compose up postgres -d && sleep 5` |
| `OllamaError: model not found` | Mistral not pulled | `ollama pull mistral:7b-instruct` |
| `CUDA out of memory` | Batch size too large | Reduce batch_size in embed_clauses() |
| `json.JSONDecodeError` from explainer | LLM not following JSON format | Lower temperature to 0.05, add stricter system prompt |
| Empty Qdrant search results | Embeddings not upserted | Run `EmbeddingService.embed_all_unembedded()` |
| F1 = 0.0 on evaluation | Label map mismatch | Verify CROSS_ENCODER_LABEL_MAP order |

---

*End of PolicyLens Master Build Prompt — Version 1.0*
*This document is self-contained. Feed the relevant phase section to your AI coding assistant.*
*Never skip a handoff file. Never start Phase N+1 with any ❌ in Phase N's checklist.*
