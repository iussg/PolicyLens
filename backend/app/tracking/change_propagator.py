"""
Change propagation: re-evaluates only changed clauses for new contradictions.
"""
import logging
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.detection.engine import ContradictionEngine
from app.models.contradiction import Contradiction
from app.models.document import Document
from app.tracking.diff_engine import PolicyDiff, PolicyDiffEngine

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
        """
        Initialize the change propagator.

        Args:
            db: SQLAlchemy session for database operations.
        """
        self.db = db
        self.diff_engine = PolicyDiffEngine()
        self.detection_engine = ContradictionEngine(db)

    def propagate(self, old_document_id: str, new_document_id: str) -> ChangeReport:
        """
        Run change propagation between two document versions.

        Args:
            old_document_id: UUID of previous version.
            new_document_id: UUID of new version.

        Returns:
            ChangeReport describing what changed.
        """
        import uuid

        old_doc = self.db.get(Document, uuid.UUID(old_document_id))
        new_doc = self.db.get(Document, uuid.UUID(new_document_id))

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
        resolved = self._find_resolved_contradictions(old_document_id, diff)

        return ChangeReport(
            document_id=new_document_id,
            document_title=new_doc.title,
            diff_summary=diff.summary(),
            new_contradictions=[{"id": str(c.id)} for c in new_contradictions],
            resolved_contradictions=[{"id": str(c.id)} for c in resolved],
            clauses_rescanned=len(changed_clauses),
        )

    def _find_resolved_contradictions(
        self, old_doc_id: str, diff: PolicyDiff
    ) -> list[Contradiction]:
        """
        Mark contradictions as resolved if their clause was deleted or modified.

        Args:
            old_doc_id: UUID string of the old document.
            diff: PolicyDiff containing modified and deleted clause info.

        Returns:
            List of Contradiction objects marked as resolved.
        """
        resolved = []

        for clause_change in diff.modified:
            old_contradictions = (
                self.db.query(Contradiction)
                .filter(
                    (Contradiction.clause_a_id == clause_change.old_clause.id)
                    | (Contradiction.clause_b_id == clause_change.old_clause.id)
                )
                .filter(Contradiction.is_resolved == False)  # noqa: E712
                .all()
            )

            for contradiction in old_contradictions:
                contradiction.is_resolved = True
                contradiction.resolved_at = datetime.now(timezone.utc)
                resolved.append(contradiction)

        self.db.commit()
        return resolved
