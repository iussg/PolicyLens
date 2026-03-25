"""Pydantic request and response schemas."""
from pydantic import BaseModel


class DocumentResponse(BaseModel):
    """Response schema for a single document."""

    id: str
    title: str
    organization: str | None
    domain: str | None
    version: int
    clause_count: int
    created_at: str


class DocumentListResponse(BaseModel):
    """Response schema for paginated document list."""

    documents: list[DocumentResponse]
    total: int


class ContradictionResponse(BaseModel):
    """Response schema for a detected contradiction."""

    id: str
    clause_a_id: str
    clause_b_id: str
    contradiction_prob: float
    severity: str | None
    contradiction_type: str | None
    plain_english_explanation: str | None
    suggested_resolution: str | None
    is_resolved: bool
    created_at: str


class ContradictionListResponse(BaseModel):
    """Response schema for paginated contradiction list."""

    contradictions: list[ContradictionResponse]
    total: int


class ScanResponse(BaseModel):
    """Response for a scan operation."""

    document_id: str
    contradictions_found: int
    message: str


class ChangeReportResponse(BaseModel):
    """Response schema for change propagation report."""

    document_id: str
    document_title: str
    diff_summary: str
    new_contradictions: list[dict]
    resolved_contradictions: list[dict]
    clauses_rescanned: int
