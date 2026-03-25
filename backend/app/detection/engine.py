"""
Contradiction detection engine.

For a given clause, retrieves semantically similar clauses from other
documents using the vector store, then runs the NLI classifier on
each candidate pair. Stores confirmed contradictions in Postgres.
"""
import logging
import uuid

from sqlalchemy.orm import Session

from app.detection.classifier import ContradictionClassifier
from app.embeddings.embedder import ClauseEmbedder
from app.embeddings.vector_store import ClauseVectorStore
from app.models.clause import Clause
from app.models.contradiction import Contradiction
from app.models.document import Document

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
        """
        Initialize the contradiction detection engine.

        Args:
            db: SQLAlchemy session for database operations.
            top_k: Maximum similar clauses to retrieve per clause.
        """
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
        doc = self.db.get(Document, uuid.UUID(document_id))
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
        """
        Scan a single clause against the corpus for contradictions.

        Args:
            clause: The clause to scan.
            source_doc: The document the clause belongs to.

        Returns:
            List of newly created Contradiction objects.
        """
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
                if self._find_existing(str(clause.id), scored_clause.clause_id):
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
        """
        Check if a contradiction pair already exists in DB.

        Args:
            clause_a_id: UUID string of first clause.
            clause_b_id: UUID string of second clause.

        Returns:
            True if this pair already exists, False otherwise.
        """
        a = uuid.UUID(clause_a_id)
        b = uuid.UUID(clause_b_id)
        existing = (
            self.db.query(Contradiction)
            .filter(
                (
                    (Contradiction.clause_a_id == a)
                    & (Contradiction.clause_b_id == b)
                )
                | (
                    (Contradiction.clause_a_id == b)
                    & (Contradiction.clause_b_id == a)
                )
            )
            .first()
        )
        return existing is not None
