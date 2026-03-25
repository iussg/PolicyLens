"""Service that reads clauses from Postgres, embeds them, and stores in Qdrant."""
import logging

from sqlalchemy.orm import Session

from app.embeddings.embedder import ClauseEmbedder
from app.embeddings.vector_store import ClauseVectorStore
from app.models.clause import Clause
from app.models.document import Document

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Orchestrates embedding of clauses from Postgres into Qdrant.

    Tracks which clauses have been embedded via the embedding_id field
    on the Clause model. Skips already-embedded clauses.
    """

    def __init__(self, db: Session):
        """
        Initialize the embedding service.

        Args:
            db: SQLAlchemy session for database operations.
        """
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
        import uuid

        doc = self.db.get(Document, uuid.UUID(document_id))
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
        """
        Embed all clauses across all documents that haven't been embedded yet.

        Returns:
            Dict mapping document title to number of clauses embedded.
        """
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
