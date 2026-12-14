"""Conditional routing policy and loop bounds."""

from __future__ import annotations

from schemas.models import ClaimVerification, RoutingDecision, VerificationReport, VerificationStatus
from workflows.routing import decide_routing, next_node


def report(*statuses: VerificationStatus) -> VerificationReport:
    return VerificationReport(
        verifications=[
            ClaimVerification(
                claim_id=f"CLM-{index}",
                status=status,
                reason="test",
                recommended_action=RoutingDecision.APPROVE,
            )
            for index, status in enumerate(statuses, start=1)
        ]
    )


def test_all_verified_approves(settings):
    decision = decide_routing(
        report(VerificationStatus.VERIFIED),
        revision_count=0,
        retrieval_attempts=1,
        settings=settings,
        has_evidence=True,
    )
    assert decision == RoutingDecision.APPROVE


def test_unsupported_requests_revision_within_limit(settings):
    decision = decide_routing(
        report(VerificationStatus.VERIFIED, VerificationStatus.UNSUPPORTED),
        revision_count=1,
        retrieval_attempts=1,
        settings=settings,
        has_evidence=True,
    )
    assert decision == RoutingDecision.REQUEST_REVISION


def test_unsupported_escalates_at_limit(settings):
    decision = decide_routing(
        report(VerificationStatus.UNSUPPORTED),
        revision_count=settings.max_revisions,
        retrieval_attempts=1,
        settings=settings,
        has_evidence=True,
    )
    assert decision == RoutingDecision.ESCALATE_TO_HUMAN


def test_contradiction_escalates_immediately(settings):
    decision = decide_routing(
        report(VerificationStatus.CONTRADICTORY),
        revision_count=0,
        retrieval_attempts=1,
        settings=settings,
        has_evidence=True,
    )
    assert decision == RoutingDecision.ESCALATE_TO_HUMAN


def test_missing_evidence_requests_more_within_limit(settings):
    decision = decide_routing(
        report(VerificationStatus.VERIFIED),
        revision_count=0,
        retrieval_attempts=1,
        settings=settings,
        has_evidence=True,
        insufficient_evidence=True,
    )
    assert decision == RoutingDecision.REQUEST_MORE_EVIDENCE


def test_missing_evidence_escalates_at_limit(settings):
    decision = decide_routing(
        report(VerificationStatus.VERIFIED),
        revision_count=0,
        retrieval_attempts=settings.max_retrieval_attempts,
        settings=settings,
        has_evidence=True,
        insufficient_evidence=True,
    )
    assert decision == RoutingDecision.ESCALATE_TO_HUMAN


def test_no_evidence_and_no_attempts_left_escalates(settings):
    decision = decide_routing(
        None,
        revision_count=0,
        retrieval_attempts=settings.max_retrieval_attempts,
        settings=settings,
        has_evidence=False,
    )
    assert decision == RoutingDecision.ESCALATE_TO_HUMAN


def test_next_node_maps_decisions(settings):
    state = {"routing": "APPROVE", "evidence": [{"evidence_id": "EV-1"}]}
    assert next_node(state, settings) == "report_agent"
    assert next_node({"routing": "REQUEST_REVISION"}, settings) == "analysis_agent"
    assert next_node({"routing": "REQUEST_MORE_EVIDENCE"}, settings) == "retrieval_agent"
    assert next_node({"routing": "ESCALATE_TO_HUMAN"}, settings) == "human_review"
