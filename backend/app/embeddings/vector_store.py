"""Qdrant vector store wrapper for clause embeddings."""
import logging
from dataclasses import dataclass

from app.core.config import get_settings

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
        """Initialize the Qdrant client and ensure collection exists."""
        from qdrant_client import QdrantClient

        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
        )
        self.collection_name = settings.qdrant_collection_name
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        """Create collection if it does not exist."""
        from qdrant_client.models import Distance, VectorParams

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
        from qdrant_client.models import PointStruct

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
        from qdrant_client.models import FieldCondition, Filter, MatchValue

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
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
        ).points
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
        """
        Return collection size and configuration.

        Returns:
            Dict with vectors_count, points_count, and status.
        """
        info = self.client.get_collection(self.collection_name)
        return {
            "vectors_count": info.vectors_count,
            "points_count": info.points_count,
            "status": str(info.status),
        }
