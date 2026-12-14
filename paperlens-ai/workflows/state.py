"""Typed shared agent state for the LangGraph workflow.

The state is JSON-serialisable (Pydantic models are stored as dicts) so LangGraph can
checkpoint it and so a human-review pause can be persisted and resumed later.
"""

from __future__ import annotations

from typing import Any, TypedDict

from rag.retriever import DEFAULT_DIMENSIONS
from schemas.models import (
    Claim,
    ClaimVerification,
    DocumentMeta,
    Evidence,
    HumanDecision,
    HumanReviewRequest,
    ReportArtifact,
    VerificationReport,
    WorkflowStatus,
    utc_now,
)


class ResearchState(TypedDict, total=False):
    session_id: str
    run_id: str
    user_query: str
    mode: str

    selected_paper_ids: list[str]
    research_dimensions: list[str]

    retrieval_queries: list[str]
    retrieval_requests: list[str]
    evidence: list[dict[str, Any]]
    evidence_summary: str
    insufficient_evidence: bool

    draft_claims: list[dict[str, Any]]
    comparison_matrix: dict[str, Any]
    analysis_summary: str

    verification: dict[str, Any]
    verification_history: list[dict[str, Any]]
    rejected_claims: list[dict[str, Any]]
    corrected_claims: list[dict[str, Any]]
    revision_instructions: list[str]
    revision_history: list[dict[str, Any]]
    contradictions: list[dict[str, Any]]
    not_comparable: list[dict[str, Any]]

    human_review_requests: list[dict[str, Any]]
    human_decisions: list[dict[str, Any]]
    excluded_claim_ids: list[str]
    accepted_limitations: list[str]
    reviewer_notes: list[str]
    evidence_limitations: list[str]

    final_verified_claims: list[dict[str, Any]]
    final_report: dict[str, Any]
    report_markdown: str
    integrity: dict[str, Any]

    agent_logs: list[dict[str, Any]]
    revision_count: int
    retrieval_attempt_count: int
    workflow_status: str
    routing: str
    errors: list[str]
    fault_injections: list[str]
    provisional: bool
    started_at: str
    integrity_retry: int


def initial_state(
    run_id: str,
    session_id: str,
    query: str,
    paper_ids: list[str],
    dimensions: list[str] | None = None,
    mode: str = "compare",
    fault_injections: list[str] | None = None,
) -> ResearchState:
    return ResearchState(
        session_id=session_id,
        run_id=run_id,
        user_query=query,
        mode=mode,
        selected_paper_ids=list(paper_ids),
        research_dimensions=dimensions or list(DEFAULT_DIMENSIONS),
        retrieval_queries=[],
        retrieval_requests=[],
        evidence=[],
        evidence_summary="",
        insufficient_evidence=False,
        draft_claims=[],
        comparison_matrix={},
        analysis_summary="",
        verification={},
        verification_history=[],
        rejected_claims=[],
        corrected_claims=[],
        revision_instructions=[],
        revision_history=[],
        contradictions=[],
        not_comparable=[],
        human_review_requests=[],
        human_decisions=[],
        excluded_claim_ids=[],
        accepted_limitations=[],
        reviewer_notes=[],
        evidence_limitations=[],
        final_verified_claims=[],
        final_report={},
        report_markdown="",
        integrity={},
        agent_logs=[],
        revision_count=0,
        retrieval_attempt_count=0,
        workflow_status=WorkflowStatus.RUNNING.value,
        routing="",
        errors=[],
        fault_injections=fault_injections or [],
        provisional=False,
        started_at=utc_now(),
        integrity_retry=0,
    )


# --------------------------------------------------------------------- accessors
def evidence_list(state: dict[str, Any]) -> list[Evidence]:
    return [Evidence.model_validate(item) for item in state.get("evidence", [])]


def evidence_map(state: dict[str, Any]) -> dict[str, Evidence]:
    return {item.evidence_id: item for item in evidence_list(state)}


def claim_list(state: dict[str, Any], key: str = "draft_claims") -> list[Claim]:
    return [Claim.model_validate(item) for item in state.get(key, [])]


def verification_from_state(state: dict[str, Any]) -> VerificationReport | None:
    raw = state.get("verification") or {}
    if not raw:
        return None
    return VerificationReport.model_validate(raw)


def verifications_by_claim(state: dict[str, Any]) -> dict[str, ClaimVerification]:
    report = verification_from_state(state)
    return {item.claim_id: item for item in report.verifications} if report else {}


def dump_claims(claims: list[Claim]) -> list[dict[str, Any]]:
    return [claim.model_dump(mode="json") for claim in claims]


def dump_evidence(items: list[Evidence]) -> list[dict[str, Any]]:
    return [item.model_dump(mode="json") for item in items]


def dump_reviews(reviews: list[HumanReviewRequest]) -> list[dict[str, Any]]:
    return [review.model_dump(mode="json") for review in reviews]


def dump_decisions(decisions: list[HumanDecision]) -> list[dict[str, Any]]:
    return [decision.model_dump(mode="json") for decision in decisions]


def paper_dict(papers: dict[str, DocumentMeta]) -> dict[str, dict[str, Any]]:
    return {paper_id: meta.model_dump(mode="json") for paper_id, meta in papers.items()}


def report_from_state(state: dict[str, Any]) -> ReportArtifact | None:
    raw = state.get("final_report") or {}
    if not raw:
        return None
    return ReportArtifact.model_validate(raw)
