"""Document ingestion and retrieval API routes."""
import logging
import shutil
import tempfile
from datetime import date

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.schemas import DocumentListResponse, DocumentResponse
from app.core.database import get_db
from app.ingestion.pipeline import IngestionPipeline
from app.models.document import Document

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/", response_model=DocumentResponse, status_code=201)
async def ingest_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    organization: str = Form(None),
    domain: str = Form(None),
    source_url: str = Form(None),
    effective_date: str = Form(None),
    db: Session = Depends(get_db),
):
    """
    Ingest a new policy document.

    Accepts PDF or DOCX or TXT, segments into clauses, persists to database.
    Returns document metadata with clause count.

    Args:
        file: Uploaded document file (PDF, DOCX, or TXT).
        title: Human-readable document title.
        organization: Issuing organization.
        domain: Domain tag.
        source_url: Original URL if applicable.
        effective_date: ISO format date string.
        db: Database session.

    Returns:
        DocumentResponse with document metadata and clause count.
    """
    # Save upload to temp file
    suffix = "." + (file.filename or "doc").split(".")[-1]
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        parsed_date = date.fromisoformat(effective_date) if effective_date else None
        pipeline = IngestionPipeline(db)
        document = pipeline.ingest(
            file_path=tmp_path,
            title=title,
            organization=organization,
            domain=domain,
            source_url=source_url,
            effective_date=parsed_date,
        )
        clause_count = len(document.clauses)
        return DocumentResponse(
            id=str(document.id),
            title=document.title,
            organization=document.organization,
            domain=document.domain,
            version=document.version,
            clause_count=clause_count,
            created_at=document.created_at.isoformat(),
        )
    except Exception as e:
        logger.error(f"Ingestion failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=DocumentListResponse)
def list_documents(
    domain: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """
    List all ingested documents with optional domain filter.

    Args:
        domain: Optional domain filter.
        skip: Number of records to skip (pagination).
        limit: Maximum records to return.
        db: Database session.

    Returns:
        DocumentListResponse with list of documents and total count.
    """
    query = db.query(Document)
    if domain:
        query = query.filter(Document.domain == domain)
    total = query.count()
    documents = query.offset(skip).limit(limit).all()
    return DocumentListResponse(
        documents=[
            DocumentResponse(
                id=str(d.id),
                title=d.title,
                organization=d.organization,
                domain=d.domain,
                version=d.version,
                clause_count=len(d.clauses),
                created_at=d.created_at.isoformat(),
            )
            for d in documents
        ],
        total=total,
    )


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: str, db: Session = Depends(get_db)):
    """
    Retrieve a single document by ID.

    Args:
        document_id: UUID string of the document.
        db: Database session.

    Returns:
        DocumentResponse with full document metadata.
    """
    import uuid

    document = db.get(Document, uuid.UUID(document_id))
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentResponse(
        id=str(document.id),
        title=document.title,
        organization=document.organization,
        domain=document.domain,
        version=document.version,
        clause_count=len(document.clauses),
        created_at=document.created_at.isoformat(),
    )
