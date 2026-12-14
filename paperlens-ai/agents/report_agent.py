"""Agent 4 — Report Agent.

Assembles the final report exclusively from verified claims, preserves citations,
keeps published findings separate from interpretation and records unresolved issues.
It never invents a claim: every sentence is either a verified claim or system metadata.
"""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, append_log
from schemas.models import (
    Claim,
    ClaimVerification,
    ComparisonMatrix,
    HumanDecision,
    HumanReviewRequest,
    VerificationStatus,
)
from services.report_generator import ReportGenerator, ReportInputs
from workflows.state import (
    claim_list,
    evidence_map,
    verification_from_state,
)

APPROVED_STATUSES = {
    VerificationStatus.VERIFIED,
    VerificationStatus.PARTIALLY_SUPPORTED,
    VerificationStatus.NOT_COMPARABLE,
}


class ReportAgent(BaseAgent):
    name = "Report Agent"
    description = "Writes the verified research comparison report and exports."

    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        started = self.timer()
        verification = verification_from_state(state)
        claims = claim_list(state)
        evidence = evidence_map(state)
        paper_ids = set(state.get("selected_paper_ids", []))
        papers = {pid: meta for pid, meta in self.context.papers.items() if pid in paper_ids}
        verifications: dict[str, ClaimVerification] = (
            {item.claim_id: item for item in verification.verifications} if verification else {}
        )
        excluded = set(state.get("excluded_claim_ids", []))
        claims = [claim for claim in claims if claim.claim_id not in excluded]
        verifications = {cid: v for cid, v in verifications.items() if cid not in excluded}

        matrix_model = state.get("comparison_matrix") or {}
        matrix = ComparisonMatrix.model_validate(matrix_model) if matrix_model else ComparisonMatrix()
        reviews = [HumanReviewRequest.model_validate(item) for item in state.get("human_review_requests", [])]
        decisions = [HumanDecision.model_validate(item) for item in state.get("human_decisions", [])]

        provider_label = (
            "deterministic offline engine (no LLM)"
            if self.context.provider.name == "mock"
            else f"{self.context.provider.name}:{self.context.provider.model}"
        )
        inputs = ReportInputs(
            run_id=self.context.run_id,
            query=state.get("user_query", ""),
            papers=papers,
            claims=claims,
            verifications=verifications,
            matrix=matrix,
            evidence=evidence,
            contradictions=list(state.get("contradictions", [])),
            not_comparable=list(state.get("not_comparable", [])),
            reviews=reviews,
            decisions=decisions,
            analysis_summary=state.get("analysis_summary", ""),
            accepted_limitations=list(state.get("accepted_limitations", [])),
            reviewer_notes=list(state.get("reviewer_notes", [])),
            evidence_limitations=list(state.get("evidence_limitations", [])),
            integrity=None,
            provisional=bool(state.get("provisional", False)),
            revision_count=int(state.get("revision_count", 0)),
            retrieval_attempts=int(state.get("retrieval_attempt_count", 0)),
            provider_label=provider_label,
            embedding_label=self.context.manager.store.embedder.name,
            started_at=state.get("started_at", ""),
        )
        artifact = ReportGenerator().build(inputs)
        self.context.repo.save_report(artifact)

        verified_count = sum(1 for v in verifications.values() if v.status == VerificationStatus.VERIFIED)
        entry = self.log(
            status="success",
            input_summary=(
                f"claims={len(claims)} verified={verified_count} provisional={inputs.provisional} "
                f"reviews={len(reviews)}"
            ),
            output_summary=f"Report {artifact.report_id} generated ({len(artifact.markdown)} chars, provisional={artifact.provisional})",
            duration_ms=self.elapsed_ms(started),
            evidence_ids=[eid for claim in claims for eid in claim.evidence_ids][:60],
            revision_count=int(state.get("revision_count", 0)),
            details={
                "report_id": artifact.report_id,
                "verified_claim_count": artifact.verified_claim_count,
                "unresolved_claims": artifact.unresolved_claims,
                "provisional": artifact.provisional,
                "sections": 17,
            },
        )
        return {
            "final_report": artifact.model_dump(mode="json"),
            "report_markdown": artifact.markdown,
            "provisional": artifact.provisional,
            "agent_logs": append_log(state.get("agent_logs"), entry),
        }
