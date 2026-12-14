"""Pydantic schemas shared by agents, services, workflow and UI."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


# --------------------------------------------------------------------------- enums
class PaperKind(str, Enum):
    GENUINE = "genuine"
    SYNTHETIC = "synthetic"
    USER = "user_upload"


class DocumentStatus(str, Enum):
    INDEXED = "indexed"
    FAILED = "failed"
    PENDING = "pending"


class ClaimKind(str, Enum):
    PUBLISHED_FINDING = "published_finding"
    INTERPRETATION = "interpretation"


class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_SUPPORTED = "PARTIALLY_SUPPORTED"
    UNSUPPORTED = "UNSUPPORTED"
    CONTRADICTORY = "CONTRADICTORY"
    NOT_COMPARABLE = "NOT_COMPARABLE"
    HUMAN_REVIEW_REQUIRED = "HUMAN_REVIEW_REQUIRED"


class RoutingDecision(str, Enum):
    APPROVE = "APPROVE"
    REQUEST_REVISION = "REQUEST_REVISION"
    REQUEST_MORE_EVIDENCE = "REQUEST_MORE_EVIDENCE"
    ESCALATE_TO_HUMAN = "ESCALATE_TO_HUMAN"


class Comparability(str, Enum):
    DIRECTLY_COMPARABLE = "directly_comparable"
    PARTIALLY_COMPARABLE = "partially_comparable"
    NOT_DIRECTLY_COMPARABLE = "not_directly_comparable"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class HumanDecisionType(str, Enum):
    REQUEST_ADDITIONAL_EVIDENCE = "request_additional_evidence"
    EXCLUDE_CLAIM = "exclude_claim"
    ACCEPT_LIMITATION = "accept_limitation"
    SUBMIT_SOURCE = "submit_source"
    REJECT_CONCLUSION = "reject_conclusion"


# ------------------------------------------------------------------------- documents
class DocumentMeta(BaseModel):
    paper_id: str
    title: str
    filename: str
    authors: list[str] = Field(default_factory=list)
    year: int | None = None
    doi: str | None = None
    source_url: str | None = None
    license: str | None = None
    sha256: str
    page_count: int = 0
    chunk_count: int = 0
    kind: PaperKind = PaperKind.USER
    status: DocumentStatus = DocumentStatus.PENDING
    added_at: str = Field(default_factory=utc_now)
    warnings: list[str] = Field(default_factory=list)
    synthetic_label: str | None = None
    embedding_key: str = ""

    @property
    def display_authors(self) -> str:
        return ", ".join(self.authors) if self.authors else "Not reported in source metadata"

    @property
    def display_year(self) -> str:
        return str(self.year) if self.year else "n.d."


class Chunk(BaseModel):
    chunk_id: str
    paper_id: str
    paper_title: str
    page_number: int
    printed_page_label: str | None = None
    section: str | None = None
    text: str
    order_index: int = 0

    @field_validator("text")
    @classmethod
    def _non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("chunk text must not be empty")
        return value


# -------------------------------------------------------------------------- evidence
class Evidence(BaseModel):
    evidence_id: str
    paper_id: str
    paper_title: str
    filename: str
    authors: list[str] = Field(default_factory=list)
    year: int | None = None
    page_number: int
    printed_page_label: str | None = None
    section: str | None = None
    chunk_id: str
    passage: str
    score: float
    retrieval_query: str = ""
    kind: PaperKind = PaperKind.USER

    @property
    def citation(self) -> str:
        parts = [self.paper_title, self.page_ref]
        if self.section:
            parts.append(self.section)
        return f"[{', '.join(parts)}]"

    @property
    def page_ref(self) -> str:
        """Honest page reference: physical PDF pages vs logical pages for text sources."""
        if self.filename.lower().endswith(".pdf"):
            return f"PDF p. {self.page_number}"
        return f"logical p. {self.page_number}"


# ---------------------------------------------------------------------------- claims
class NumericalResult(BaseModel):
    metric: str
    value: float
    unit: str | None = None
    dataset: str | None = None
    context: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)

    @property
    def display(self) -> str:
        unit = f" {self.unit}" if self.unit else ""
        dataset = f" on {self.dataset}" if self.dataset else ""
        return f"{self.metric} = {self.value:g}{unit}{dataset}"


class Claim(BaseModel):
    claim_id: str
    text: str
    dimension: str
    kind: ClaimKind = ClaimKind.PUBLISHED_FINDING
    evidence_ids: list[str] = Field(default_factory=list)
    paper_ids: list[str] = Field(default_factory=list)
    numerical_results: list[NumericalResult] = Field(default_factory=list)
    comparability: Comparability | None = None
    comparability_reason: str | None = None
    origin: str = "analysis_agent"
    revised_from: str | None = None
    revision_note: str | None = None


class ClaimVerification(BaseModel):
    claim_id: str
    status: VerificationStatus
    reason: str
    supporting_evidence_ids: list[str] = Field(default_factory=list)
    conflicting_evidence_ids: list[str] = Field(default_factory=list)
    suggested_correction: str | None = None
    recommended_action: RoutingDecision = RoutingDecision.APPROVE
    checks: list[str] = Field(default_factory=list)
    semantic_review: str | None = None
    original_text: str = ""


class VerificationReport(BaseModel):
    verifications: list[ClaimVerification] = Field(default_factory=list)
    routing: RoutingDecision = RoutingDecision.APPROVE
    summary: str = ""
    revision_instructions: list[str] = Field(default_factory=list)
    evidence_requests: list[str] = Field(default_factory=list)
    contradictions: list[dict[str, Any]] = Field(default_factory=list)
    not_comparable: list[dict[str, Any]] = Field(default_factory=list)
    approved_claim_ids: list[str] = Field(default_factory=list)

    def status_counts(self) -> dict[str, int]:
        counts = {status.value: 0 for status in VerificationStatus}
        for item in self.verifications:
            counts[item.status.value] = counts.get(item.status.value, 0) + 1
        return counts


# ----------------------------------------------------------------------- comparison
class ComparisonCell(BaseModel):
    dimension: str
    paper_id: str
    value: str
    evidence_ids: list[str] = Field(default_factory=list)
    comparability: Comparability = Comparability.INSUFFICIENT_EVIDENCE
    comparability_reason: str | None = None


class ComparisonMatrix(BaseModel):
    dimensions: list[str] = Field(default_factory=list)
    paper_ids: list[str] = Field(default_factory=list)
    cells: list[ComparisonCell] = Field(default_factory=list)
    comparability: list[dict[str, Any]] = Field(default_factory=list)

    def to_rows(self) -> list[dict[str, str]]:
        rows: list[dict[str, str]] = []
        titles = {}
        for cell in self.cells:
            titles.setdefault(cell.paper_id, cell.paper_id)
            row = {"dimension": cell.dimension}
            rows.append(row)
        by_dimension: dict[str, dict[str, str]] = {}
        for cell in self.cells:
            bucket = by_dimension.setdefault(cell.dimension, {})
            bucket[cell.paper_id] = cell.value
        out = []
        for dimension, values in by_dimension.items():
            row = {"Dimension": dimension}
            for paper_id, value in values.items():
                row[titles.get(paper_id, paper_id)] = value
            out.append(row)
        return out


# -------------------------------------------------------------------------- reports
class ReportArtifact(BaseModel):
    report_id: str
    run_id: str
    title: str
    markdown: str
    provisional: bool = False
    created_at: str = Field(default_factory=utc_now)
    verified_claim_count: int = 0
    unresolved_claims: int = 0
    citations_checked: int = 0
    integrity_passed: bool = True
    integrity_notes: list[str] = Field(default_factory=list)


# --------------------------------------------------------------------- human review
class HumanReviewRequest(BaseModel):
    review_id: str
    run_id: str
    claim_id: str | None = None
    claim_text: str = ""
    reason: str
    status: VerificationStatus = VerificationStatus.HUMAN_REVIEW_REQUIRED
    supporting_evidence_ids: list[str] = Field(default_factory=list)
    conflicting_evidence_ids: list[str] = Field(default_factory=list)
    recommended_actions: list[HumanDecisionType] = Field(
        default_factory=lambda: [
            HumanDecisionType.REQUEST_ADDITIONAL_EVIDENCE,
            HumanDecisionType.EXCLUDE_CLAIM,
            HumanDecisionType.ACCEPT_LIMITATION,
            HumanDecisionType.REJECT_CONCLUSION,
        ]
    )
    created_at: str = Field(default_factory=utc_now)
    resolved_at: str | None = None


class HumanDecision(BaseModel):
    review_id: str
    decision: HumanDecisionType
    reviewer_note: str = ""
    claim_id: str | None = None
    created_at: str = Field(default_factory=utc_now)


# --------------------------------------------------------------------- agent traces
class AgentLog(BaseModel):
    log_id: str = Field(default_factory=lambda: new_id("LOG"))
    run_id: str
    agent: str
    status: Literal["started", "success", "warning", "failed", "routed"] = "success"
    started_at: str = Field(default_factory=utc_now)
    duration_ms: int = 0
    input_summary: str = ""
    output_summary: str = ""
    evidence_ids: list[str] = Field(default_factory=list)
    routing_decision: str | None = None
    revision_count: int = 0
    details: dict[str, Any] = Field(default_factory=dict)


class WorkflowStatus(str, Enum):
    RUNNING = "running"
    APPROVED = "approved"
    AWAITING_HUMAN_REVIEW = "awaiting_human_review"
    COMPLETED = "completed"
    FAILED = "failed"


class RunRecord(BaseModel):
    run_id: str
    session_id: str
    query: str
    mode: str
    status: WorkflowStatus
    created_at: str
    updated_at: str
    revision_count: int = 0
    retrieval_attempts: int = 0
    paper_ids: list[str] = Field(default_factory=list)
    routing: str | None = None


class IntegrityCheck(BaseModel):
    passed: bool
    citations_checked: int = 0
    invalid_evidence_ids: list[str] = Field(default_factory=list)
    unsupported_numbers: list[str] = Field(default_factory=list)
    unverified_claims: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class StructuredVerdict(BaseModel):
    """Shape individual verdicts returned by the LLM semantic reviewer."""

    verdicts: list[dict[str, Any]] = Field(default_factory=list)


class QueryPlan(BaseModel):
    queries: list[str] = Field(default_factory=list)
    dimensions: list[str] = Field(default_factory=list)


class NarrativeOut(BaseModel):
    narrative: str = ""
