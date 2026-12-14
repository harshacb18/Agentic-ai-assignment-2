"""Human-in-the-loop escalation, decisions and workflow resumption."""

from __future__ import annotations

from schemas.models import HumanDecisionType, VerificationStatus
from workflows.human_review import HumanReviewService


def _escalated_run(workflow, fixtures):
    return workflow.run(
        query="Compare the reported accuracy of the selected studies on CIC-IDS2017.",
        paper_ids=[fixtures["A"], fixtures["C"]],
        session_id="t-human",
    )


def test_escalation_creates_pending_reviews(workflow, repo, fixtures):
    state = _escalated_run(workflow, fixtures)
    service = HumanReviewService(repo)
    pending = service.pending(state["run_id"])
    assert pending
    assert all(review.reason for review in pending)
    assert state["workflow_status"] == "awaiting_human_review"


def test_exclude_and_accept_limitation_then_resume(workflow, repo, fixtures):
    state = _escalated_run(workflow, fixtures)
    run_id = state["run_id"]
    service = HumanReviewService(repo)
    pending = service.pending(run_id)

    review = pending[0]
    service.record_decision(
        review_id=review.review_id,
        decision=HumanDecisionType.EXCLUDE_CLAIM,
        note="Conflicting evidence cannot be resolved from the indexed sources.",
        claim_id=review.claim_id,
    )
    service.record_decision(
        review_id=review.review_id,
        decision=HumanDecisionType.ACCEPT_LIMITATION,
        note="Accepted limitation: the two studies report incompatible accuracy on CIC-IDS2017.",
    )
    for extra in pending[1:]:
        service.record_decision(
            review_id=extra.review_id,
            decision=HumanDecisionType.ACCEPT_LIMITATION,
            note="Accepted limitation: datasets differ, no ranking is possible.",
        )

    resumed = workflow.resume(run_id=run_id, decisions=service.decisions(run_id))

    assert resumed["final_report"]["report_id"]
    assert "## 14. Human review status" in resumed["report_markdown"]
    assert "Accepted limitation" in resumed["report_markdown"]
    assert review.claim_id in resumed["excluded_claim_ids"]
    assert resumed["workflow_status"] == "completed"
    assert repo.list_reviews(status="pending") == []


def test_human_exclusion_does_not_verify_claim(workflow, repo, fixtures):
    state = _escalated_run(workflow, fixtures)
    run_id = state["run_id"]
    service = HumanReviewService(repo)
    review = service.pending(run_id)[0]
    service.record_decision(
        review_id=review.review_id,
        decision=HumanDecisionType.EXCLUDE_CLAIM,
        claim_id=review.claim_id,
    )
    resumed = workflow.resume(run_id=run_id, decisions=service.decisions(run_id))

    verified_ids = {
        item["claim_id"]
        for item in resumed["verification"]["verifications"]
        if item["status"] == VerificationStatus.VERIFIED.value
    }
    assert review.claim_id not in verified_ids or review.claim_id in resumed["excluded_claim_ids"]
    for claim in resumed["final_verified_claims"]:
        assert claim["claim_id"] not in resumed["excluded_claim_ids"]


def test_request_additional_evidence_reruns_retrieval(workflow, repo, fixtures):
    state = workflow.run(
        query="What F1-score does the proposed model achieve on the TON-IoT dataset?",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-human-evidence",
    )
    run_id = state["run_id"]
    service = HumanReviewService(repo)
    review = service.pending(run_id)[0]
    service.record_decision(
        review_id=review.review_id,
        decision=HumanDecisionType.REQUEST_ADDITIONAL_EVIDENCE,
        note="Look specifically for TON-IoT evaluation results.",
    )
    before = state["retrieval_attempt_count"]
    resumed = workflow.resume(run_id=run_id, decisions=service.decisions(run_id))

    assert resumed["retrieval_attempt_count"] > before
    # Evidence is still insufficient, so the report must stay provisional.
    assert resumed["provisional"] is True
    assert resumed["final_report"]["provisional"] is True


def test_decision_mapping_never_upgrades_claims():
    from schemas.models import Claim, ClaimVerification, HumanDecision, HumanReviewRequest, VerificationStatus

    claim = Claim(claim_id="CLM-1", text="unverified", dimension="reported_results")
    verdict = ClaimVerification(
        claim_id="CLM-1",
        status=VerificationStatus.UNSUPPORTED,
        reason="no support",
        original_text="unverified",
    )
    review = HumanReviewRequest(review_id="HR-1", run_id="run", claim_id="CLM-1", reason="no support")
    decisions = [
        HumanDecision(review_id="HR-1", decision=HumanDecisionType.REJECT_CONCLUSION, reviewer_note="rejected")
    ]
    outcome = HumanReviewService.apply_decisions([claim], {"CLM-1": verdict}, decisions, [review])
    assert outcome["reject_conclusion"] is True
    assert verdict.status == VerificationStatus.UNSUPPORTED
    assert outcome["excluded_claim_ids"] == []


def test_resume_unknown_run_raises(workflow):
    try:
        workflow.resume(run_id="RUN-does-not-exist")
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("resuming an unknown run should raise")
