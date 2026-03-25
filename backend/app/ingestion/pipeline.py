"""Ingestion pipeline: load → segment → persist."""
import logging
import uuid
from datetime import date
from pathlib import Path

from sqlalchemy.orm import Session

from app.ingestion.loaders import PolicyLoader
from app.ingestion.segmenter import ClauseSegmenter
from app.models.clause import Clause
from app.models.document import Document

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
        """
        Initialize the ingestion pipeline.

        Args:
            db: SQLAlchemy session for database operations.
        """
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
