"""
Policy document diff engine.

Computes semantic differences between document versions to identify
which clauses require re-evaluation for contradictions.
"""
import logging
from dataclasses import dataclass

from app.embeddings.embedder import ClauseEmbedder
from app.models.clause import Clause
from app.models.document import Document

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
        """Return a human-readable summary of changes.

        Returns:
            String describing added, modified, deleted, and unchanged counts.
        """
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
    3. Pairs with similarity < SEMANTIC_CHANGE_THRESHOLD are 'modified'
    4. Unmatched old clauses = deleted; unmatched new clauses = added
    """

    def __init__(self):
        """Initialize the diff engine with a ClauseEmbedder."""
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
        added: list[Clause] = []
        deleted: list[Clause] = []
        modified: list[ClauseChange] = []
        unchanged: list[Clause] = []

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
                    modified.append(
                        ClauseChange(
                            old_clause=old_clause,
                            new_clause=new_clause,
                            similarity=similarity,
                            change_type="modified",
                        )
                    )

        # Step 2: Unmatched clauses
        unmatched_old = [c for c in old_clauses if c.id not in matched_old]
        unmatched_new = [c for c in new_clauses if c.id not in matched_new]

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
