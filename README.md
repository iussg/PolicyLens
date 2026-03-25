# PolicyLens

PolicyLens is an end-to-end AI system designed to detect, explain, and track semantic contradictions between policy documents at corpus scale. It uses an advanced Retrieval-Augmented Generation (RAG) architecture paired with state-of-the-art Natural Language Inference (NLI) to flag intersecting clauses that present contradictory constraints.

## Features

- **Multi-modal Document Ingestion:** Parses PDFs, DOCX, and TXT files, and applies structural segmentation to break documents down into processable clauses.
- **Deep Semantic Embeddings:** Uses `e5-large-v2` via Qdrant for accurate semantic-vector retrieval of related clauses.
- **Contradiction Detection:** Leverages an NLI (`DeBERTa-v3-large`) classifier to rigorously evaluate whether two related clauses contradict each other.
- **Natural Language Explanations:** Employs Mistral-7B (via Ollama) to articulate precisely *why* two clauses conflict.
- **Automated Change Tracking:** A graph-based propagation engine efficiently updates the contradiction network when one document is modified.
- **Interactive Dashboard:** A Next.js 14 frontend featuring Cytoscape.js for visualizing the contradiction network interactively.

## Tech Stack
- **Backend:** FastAPI, Python 3.13, SQLAlchemy, Alembic, PostgreSQL
- **AI/ML:** PyTorch, Transformers, SentenceTransformers, MLflow
- **Vector Store:** Qdrant
- **Frontend:** Next.js 14 (App Router), React, Tailwind CSS, Recharts, Cytoscape.js

## Quick Start

### 1. Start Infrastructure
Ensure Docker Desktop is running, then start Postgres and Qdrant:
```bash
docker-compose up -d
```

### 2. Backend API
Install dependencies and run the API server.
```bash
cd backend
pip install -r requirements.txt  # Or manually install with pip
python -m alembic upgrade head
python -m uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Dashboard
Start the local Next.js development server.
```bash
cd frontend
npm install
npm run dev
```

Navigate to `http://localhost:3000` to interact with the system.
