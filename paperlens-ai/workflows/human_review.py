"""Human-in-the-loop escalation and decision handling."""

from __future__ import annotations

from typing import Any

from schemas.models import (
    Claim,
    ClaimVerification,
    Evidence,
    HumanDecision,
    HumanDecisionType,
    HumanReviewRequest,
    VerificationReport,
    VerificationStatus,
    new_id,
    utc_now,
)
from services.persistence import Repository

ESCALATION_STATUSES = {
    VerificationStatus.UNSUPPORTED,
    VerificationStatus.CONTRADICTORY,
    VerificationStatus.HUMAN_REVIEW_REQUIRED,
}

DECISION_LABELS = {
    HumanDecisionType.REQUEST_ADDITIONAL_EVIDENCE: "Request additional evidence (re-run retrieval)",
    HumanDecisionType.EXCLUDE_CLAIM: "Exclude the unsupported claim",
    HumanDecisionType.ACCEPT_LIMITATION: "Accept the documented limitation",
    HumanDecisionType.SUBMIT_SOURCE: "Submit additional source material",
    HumanDecisionType.REJECT_CONCLUSION: "Reject the proposed conclusion",
}


class HumanReviewService:
    def __init__(self, repository: Repository) -> None:
        self.repo = repository

    def create_requests(
        self,
        run_id: str,
        verification: VerificationReport | None,
        evidence: dict[str, Evidence],
        claims: list[Claim] | None = None,
        insufficient_reason: str | None = None,
    ) -> list[HumanReviewRequest]:
        claims = claims or []
        by_id = {claim.claim_id: claim for claim in claims}
        existing = {review.review_id: review for review in self.repo.list_reviews(limit=500)}
        requests: list[HumanReviewRequest] = []

        for verdict in verification.verifications if verification else []:
            if verdict.status not in ESCALATION_STATUSES:
                continue
            claim = by_id.get(verdict.claim_id)
            # Contradictions raised for single-paper restatements are already covered by
            # the cross-paper claim; do not flood the reviewer with duplicates.
            if verdict.status == VerificationStatus.CONTRADICTORY and claim is not None and len(claim.paper_ids) < 2:
                continue
            reason = verdict.reason
            if verdict.status == VerificationStatus.UNSUPPORTED:
                reason = (
                    "Claim remains unverified; the workflow escalated instead of publishing it. "
                    + verdict.reason
                )
            request = HumanReviewRequest(
                review_id=f"HR-{verdict.claim_id.split('-')[-1]}",
                run_id=run_id,
                claim_id=verdict.claim_id,
                claim_text=verdict.original_text or (claim.text if claim else ""),
                reason=reason,
                status=VerificationStatus.HUMAN_REVIEW_REQUIRED,
                supporting_evidence_ids=list(verdict.supporting_evidence_ids),
                conflicting_evidence_ids=list(verdict.conflicting_evidence_ids),
            )
            if request.review_id not in existing:
                self.repo.save_review(request)
            requests.append(request)

        if insufficient_reason and not requests:
            request = HumanReviewRequest(
                review_id=f"HR-{new_id('EV')[-8:]}",
                run_id=run_id,
                claim_id=None,
                claim_text="",
                reason=insufficient_reason,
                status=VerificationStatus.HUMAN_REVIEW_REQUIRED,
            )
            if request.review_id not in existing:
                self.repo.save_review(request)
            requests.append(request)
        return requests

    def pending(self, run_id: str | None = None) -> list[HumanReviewRequest]:
        reviews = self.repo.list_reviews(status="pending")
        return [review for review in reviews if run_id is None or review.run_id == run_id]

    def decisions(self, run_id: str) -> list[HumanDecision]:
        reviews = [review for review in self.repo.list_reviews(limit=500) if review.run_id == run_id]
        decisions: list[HumanDecision] = []
        for review in reviews:
            decisions.extend(self.repo.list_decisions(review.review_id))
        return decisions

    def record_decision(
        self,
        review_id: str,
        decision: HumanDecisionType,
        note: str = "",
        claim_id: str | None = None,
    ) -> HumanDecision:
        record = HumanDecision(
            review_id=review_id,
            decision=decision,
            reviewer_note=note.strip(),
            claim_id=claim_id,
        )
        self.repo.add_decision(record)
        self.repo.resolve_review(review_id)
        return record

    @staticmethod
    def apply_decisions(
        claims: list[Claim],
        verifications: dict[str, ClaimVerification],
        decisions: list[HumanDecision],
        reviews: list[HumanReviewRequest],
    ) -> dict[str, Any]:
        """Translate reviewer decisions into state changes.

        A human decision never upgrades a claim to verified; it can only exclude
        claims, record limitations, request more evidence or reject conclusions.
        """
        review_claim = {review.review_id: review.claim_id for review in reviews}
        excluded: list[str] = []
        limitations: list[str] = []
        notes: list[str] = []
        reject_conclusion = False
        needs_more_evidence = False
        submit_source = False

        for decision in decisions:
            claim_id = decision.claim_id or review_claim.get(decision.review_id)
            if decision.decision == HumanDecisionType.EXCLUDE_CLAIM:
                if claim_id:
                    excluded.append(claim_id)
                notes.append(
                    f"Claim {claim_id or 'n/a'} excluded by reviewer."
                    + (f" Note: {decision.reviewer_note}" if decision.reviewer_note else "")
                )
            elif decision.decision == HumanDecisionType.ACCEPT_LIMITATION:
                limitations.append(
                    decision.reviewer_note
                    or f"Unresolved evidence limitation accepted for claim {claim_id or 'n/a'}."
                )
            elif decision.decision == HumanDecisionType.REJECT_CONCLUSION:
                reject_conclusion = True
                notes.append(
                    "Reviewer rejected the proposed conclusion."
                    + (f" Note: {decision.reviewer_note}" if decision.reviewer_note else "")
                )
            elif decision.decision == HumanDecisionType.REQUEST_ADDITIONAL_EVIDENCE:
                needs_more_evidence = True
                notes.append(
                    "Reviewer requested additional evidence."
                    + (f" Query: {decision.reviewer_note}" if decision.reviewer_note else "")
                )
            elif decision.decision == HumanDecisionType.SUBMIT_SOURCE:
                submit_source = True
                notes.append(
                    "Reviewer supplied additional source material."
                    + (f" Details: {decision.reviewer_note}" if decision.reviewer_note else "")
                )
        return {
            "excluded_claim_ids": list(dict.fromkeys(excluded)),
            "accepted_limitations": limitations,
            "reviewer_notes": notes,
            "reject_conclusion": reject_conclusion,
            "needs_more_evidence": needs_more_evidence or submit_source,
        }


def unresolved_summary(reviews: list[HumanReviewRequest]) -> str:
    pending = [review for review in reviews if not review.resolved_at]
    if not pending:
        return "All review requests were resolved."
    return f"{len(pending)} review request(s) remain unresolved."
