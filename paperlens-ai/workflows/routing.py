"""Conditional routing for the research workflow (bounded loops, explicit escalation)."""

from __future__ import annotations

from typing import Any

from config.settings import Settings
from schemas.models import RoutingDecision, VerificationReport, VerificationStatus

# Node names must not collide with state keys (LangGraph constraint).
NODE_REPORT = "report_agent"
NODE_ANALYSIS = "analysis_agent"
NODE_RETRIEVAL = "retrieval_agent"
NODE_HUMAN = "human_review"
NODE_END = "end"


def decide_routing(
    verification: VerificationReport | None,
    *,
    revision_count: int,
    retrieval_attempts: int,
    settings: Settings,
    has_evidence: bool,
    insufficient_evidence: bool = False,
) -> RoutingDecision:
    """Pure routing policy so it can be unit-tested without LangGraph."""
    max_revisions = settings.max_revisions
    max_retrievals = settings.max_retrieval_attempts
    if verification is None:
        return RoutingDecision.REQUEST_MORE_EVIDENCE if retrieval_attempts < max_retrievals else RoutingDecision.ESCALATE_TO_HUMAN

    statuses = [item.status for item in verification.verifications]

    if any(status == VerificationStatus.CONTRADICTORY for status in statuses):
        return RoutingDecision.ESCALATE_TO_HUMAN
    if any(status == VerificationStatus.HUMAN_REVIEW_REQUIRED for status in statuses):
        return RoutingDecision.ESCALATE_TO_HUMAN

    unsupported = [status for status in statuses if status == VerificationStatus.UNSUPPORTED]
    if unsupported:
        if revision_count < max_revisions:
            return RoutingDecision.REQUEST_REVISION
        return RoutingDecision.ESCALATE_TO_HUMAN

    if not has_evidence or not statuses or insufficient_evidence:
        if retrieval_attempts < max_retrievals:
            return RoutingDecision.REQUEST_MORE_EVIDENCE
        return RoutingDecision.ESCALATE_TO_HUMAN

    return RoutingDecision.APPROVE


def next_node(state: dict[str, Any], settings: Settings) -> str:
    """LangGraph conditional-edge function: maps the routing decision to a node name."""
    from workflows.state import verification_from_state

    verification = verification_from_state(state)
    decision = state.get("routing") or decide_routing(
        verification,
        revision_count=int(state.get("revision_count", 0)),
        retrieval_attempts=int(state.get("retrieval_attempt_count", 0)),
        settings=settings,
        has_evidence=bool(state.get("evidence")),
        insufficient_evidence=bool(state.get("insufficient_evidence")),
    )
    if decision == RoutingDecision.APPROVE:
        return NODE_REPORT
    if decision == RoutingDecision.REQUEST_REVISION:
        return NODE_ANALYSIS
    if decision == RoutingDecision.REQUEST_MORE_EVIDENCE:
        return NODE_RETRIEVAL
    return NODE_HUMAN


def routing_explanation(state: dict[str, Any]) -> str:
    """Human-readable rationale for the Agent Activity page."""
    verification = verification_from_state(state)
    if verification is None:
        return "No verification result available yet."
    counts = verification.status_counts()
    parts = [f"{status}: {count}" for status, count in counts.items() if count]
    return f"Routing = {verification.routing.value} ({', '.join(parts) or 'no claims'}). {verification.summary}"
