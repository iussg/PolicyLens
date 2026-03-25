"""Contradiction detection API routes."""
import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas import ContradictionListResponse, ContradictionResponse, ScanResponse
from app.core.database import get_db
from app.detection.engine import ContradictionEngine
from app.models.clause import Clause
from app.models.contradiction import Contradiction

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/contradictions", tags=["contradictions"])


@router.post("/scan/{document_id}", response_model=ScanResponse)
def scan_document(document_id: str, db: Session = Depends(get_db)):
    """
    Trigger a full contradiction scan for a document against the corpus.

    Args:
        document_id: UUID string of the document to scan.
        db: Database session.

    Returns:
        ScanResponse with count of contradictions found.
    """
    try:
        engine = ContradictionEngine(db)
        contradictions = engine.scan_document(document_id)
        return ScanResponse(
            document_id=document_id,
            contradictions_found=len(contradictions),
            message=f"Scan complete. Found {len(contradictions)} contradictions.",
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Scan failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=ContradictionListResponse)
def list_contradictions(
    severity: str | None = None,
    resolved: bool | None = None,
    domain: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """
    List contradictions with optional filters.

    Args:
        severity: Filter by severity (critical/major/minor).
        resolved: Filter by resolved status.
        domain: Filter by domain (requires join through clauses).
        skip: Pagination offset.
        limit: Maximum records to return.
        db: Database session.

    Returns:
        ContradictionListResponse with filtered contradictions.
    """
    query = db.query(Contradiction)
    if severity:
        query = query.filter(Contradiction.severity == severity)
    if resolved is not None:
        query = query.filter(Contradiction.is_resolved == resolved)
    total = query.count()
    items = query.order_by(Contradiction.created_at.desc()).offset(skip).limit(limit).all()
    return ContradictionListResponse(
        contradictions=[
            ContradictionResponse(
                id=str(c.id),
                clause_a_id=str(c.clause_a_id),
                clause_b_id=str(c.clause_b_id),
                contradiction_prob=c.contradiction_prob,
                severity=c.severity,
                contradiction_type=c.contradiction_type,
                plain_english_explanation=c.plain_english_explanation,
                suggested_resolution=c.suggested_resolution,
                is_resolved=c.is_resolved,
                created_at=c.created_at.isoformat(),
            )
            for c in items
        ],
        total=total,
    )


@router.get("/{contradiction_id}", response_model=ContradictionResponse)
def get_contradiction(contradiction_id: str, db: Session = Depends(get_db)):
    """
    Retrieve a single contradiction by ID.

    Args:
        contradiction_id: UUID string of the contradiction.
        db: Database session.

    Returns:
        ContradictionResponse with full details.
    """
    contradiction = db.get(Contradiction, uuid.UUID(contradiction_id))
    if not contradiction:
        raise HTTPException(status_code=404, detail="Contradiction not found")
    return ContradictionResponse(
        id=str(contradiction.id),
        clause_a_id=str(contradiction.clause_a_id),
        clause_b_id=str(contradiction.clause_b_id),
        contradiction_prob=contradiction.contradiction_prob,
        severity=contradiction.severity,
        contradiction_type=contradiction.contradiction_type,
        plain_english_explanation=contradiction.plain_english_explanation,
        suggested_resolution=contradiction.suggested_resolution,
        is_resolved=contradiction.is_resolved,
        created_at=contradiction.created_at.isoformat(),
    )


@router.patch("/{contradiction_id}/resolve", response_model=ContradictionResponse)
def resolve_contradiction(contradiction_id: str, db: Session = Depends(get_db)):
    """
    Mark a contradiction as resolved.

    Args:
        contradiction_id: UUID string of the contradiction.
        db: Database session.

    Returns:
        Updated ContradictionResponse with is_resolved=True.
    """
    from datetime import datetime, timezone

    contradiction = db.get(Contradiction, uuid.UUID(contradiction_id))
    if not contradiction:
        raise HTTPException(status_code=404, detail="Contradiction not found")
    contradiction.is_resolved = True
    contradiction.resolved_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(contradiction)
    return ContradictionResponse(
        id=str(contradiction.id),
        clause_a_id=str(contradiction.clause_a_id),
        clause_b_id=str(contradiction.clause_b_id),
        contradiction_prob=contradiction.contradiction_prob,
        severity=contradiction.severity,
        contradiction_type=contradiction.contradiction_type,
        plain_english_explanation=contradiction.plain_english_explanation,
        suggested_resolution=contradiction.suggested_resolution,
        is_resolved=contradiction.is_resolved,
        created_at=contradiction.created_at.isoformat(),
    )
