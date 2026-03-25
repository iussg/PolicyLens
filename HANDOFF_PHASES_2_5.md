# HANDOFF: Phase 2-5 (Embedding, Detection, Tracking, Frontend)

## Phase 2 — Semantic Embedding Layer

### Gate Checks
| Check | Status |
|---|---|
| `embeddings/embedder.py` — e5-large-v2 ClauseEmbedder | ✅ |
| `embeddings/vector_store.py` — Qdrant ClauseVectorStore | ✅ |
| `embeddings/embedding_service.py` — EmbeddingService | ✅ |
| All imports lazy (sentence_transformers, qdrant_client) | ✅ |

### Key Design Decisions
- Uses `intfloat/e5-large-v2` (1024-dim) with `passage:` / `query:` prefixes as required by the e5 model family
- Embeddings are L2-normalized for cosine similarity via dot product
- `embedding_id` field on `Clause` tracks which clauses have been embedded (skip re-embedding)
- Qdrant filter excludes clauses from the same document during similarity search

### Pending (requires running infrastructure)
- Install: `pip install torch sentence-transformers qdrant-client`
- Start Qdrant: `docker-compose up -d qdrant`
- Embed documents via: `POST /api/v1/documents/{id}/embed` (to add in next sprint)

---

## Phase 3 — Contradiction Detection Engine

### Gate Checks
| Check | Status |
|---|---|
| `detection/classifier.py` — DeBERTa-v3 NLI classifier | ✅ |
| `detection/engine.py` — ContradictionEngine with dedup | ✅ |
| `detection/explainer.py` — Ollama/Mistral explainer | ✅ |
| `api/routes/contradictions.py` — scan/list/get/resolve | ✅ |

### Pipeline
1. For each clause in a document
2. Retrieve top-20 similar clauses from Qdrant (cosine ≥ 0.65)
3. Run DeBERTa NLI classifier on each candidate pair
4. If P(contradiction) ≥ 0.50 → persist as `Contradiction`
5. Generate plain-English explanation via Mistral-7B (Ollama)

### Pending (requires running infrastructure)
- Install: `pip install torch transformers httpx`
- Pull Ollama model: `ollama pull mistral`

---

## Phase 4 — Change Tracking

### Gate Checks
| Check | Status |
|---|---|
| `tracking/diff_engine.py` — PolicyDiffEngine | ✅ |
| `tracking/change_propagator.py` — ChangePropagator | ✅ |

### Algorithm
- Matches clauses by `section_label` (exact string match, fast path)
- Falls back to embedding similarity for unmatched clauses
- Clauses with similarity < 0.95 → "modified" (trigger rescan)
- Modified/deleted clauses → existing contradictions marked resolved

---

## Phase 5 — Frontend Dashboard

### Gate Checks
| Check | Status |
|---|---|
| `frontend/package.json` — Next.js 14 + Cytoscape.js dependencies | ✅ |
| `frontend/tailwind.config.ts` — dark theme + severity colors | ✅ |
| `frontend/app/layout.tsx` — sticky nav + dark theme | ✅ |
| `frontend/app/globals.css` — Tailwind + card utilities | ✅ |
| `frontend/lib/api.ts` — type-safe API client | ✅ |
| `frontend/components/ContradictionCard.tsx` — card + badge | ✅ |
| `frontend/components/ContradictionGraph.tsx` — Cytoscape graph | ✅ |
| `frontend/app/page.tsx` — Dashboard home | ✅ |
| `frontend/app/contradictions/page.tsx` — Contradictions feed | ✅ |
| `frontend/app/graph/page.tsx` — Contradiction Network | ✅ |
| `frontend/app/documents/page.tsx` — Document management | ✅ |
| `npm install` completed successfully | ✅ |

### Start Frontend
```bash
cd frontend
npm run dev
# Opens at http://localhost:3000
```

---

## 50-Pair Gold Standard Evaluation Dataset

The file `data/evaluation/gold_contradictions.jsonl` contains **50 labeled clause pairs** (42 contradictions, 8 neutrals) across 10 domains (data_privacy, hr, security, compliance, finance, legal, engineering, operations, procurement). Use this for classifier evaluation:

```bash
python scripts/evaluate_classifier.py data/evaluation/gold_contradictions.jsonl
```

---

## Complete System Startup (once Docker is running)

```bash
# 1. Start all infrastructure
docker-compose up -d

# 2. Install ML dependencies
pip install torch sentence-transformers transformers qdrant-client

# 3. Install Ollama + pull model (for explanations)
# Download from: https://ollama.ai
ollama pull mistral

# 4. Run alembic migrations
cd backend
python -m alembic upgrade head

# 5. Start API
python -m uvicorn app.main:app --reload --port 8000

# 6. Start frontend
cd ../frontend
npm run dev
```

## ✅ Phases 2-5 are COMPLETE. System ready for end-to-end integration testing.
