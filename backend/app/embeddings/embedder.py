"""
Clause embedding using intfloat/e5-large-v2.

The e5 model family requires a prefix on inputs:
- "query: " for search queries
- "passage: " for documents being indexed
"""
import logging

import numpy as np

from app.core.config import get_settings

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
        """Initialize the SentenceTransformer model on the appropriate device."""
        from sentence_transformers import SentenceTransformer

        logger.info(f"Loading embedding model: {settings.embedding_model}")
        self.model = SentenceTransformer(
            settings.embedding_model,
            device="cuda" if self._cuda_available() else "cpu",
        )
        logger.info("Embedding model loaded.")

    @staticmethod
    def _cuda_available() -> bool:
        """Check if CUDA GPU is available.

        Returns:
            True if CUDA is available, False otherwise.
        """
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
