"""Agent 3 — Verification Agent.

Independent claim-by-claim review.  Deterministic checks (citation resolution, page
references, numerical values, comparability, contradiction detection) always run and
cannot be overridden by the LLM; the LLM adds a semantic second opinion that can only
*lower* confidence, never raise it above what the rules allow.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from agents.base_agent import BaseAgent, append_log
from schemas.models import (
    Claim,
    ClaimKind,
    ClaimVerification,
    Comparability,
    Evidence,
    RoutingDecision,
    VerificationReport,
    VerificationStatus,
)
from services.citation_validator import CitationValidator
from services.comparison_engine import DIMENSION_LABELS, ComparisonEngine
from services.evidence_extraction import (
    contains_overclaim_language,
    contains_superiority_language,
)
from services.prompts import load_prompt
from workflows.state import claim_list, evidence_map

SUPPORT_VERIFIED = 0.32
SUPPORT_PARTIAL = 0.18
CONTRADICTION_RELATIVE_DIFF = 0.05


def _format_value(value: float, unit: str | None) -> str:
    return f"{value:g}{unit or ''}"


class VerificationAgent(BaseAgent):
    name = "Verification Agent"
    description = "Verifies citations, numbers, comparability and contradictions; routes or escalates."

    # ------------------------------------------------------------- contradiction
    @staticmethod
    def _find_contradictions(claims: list[Claim], evidence: dict[str, Evidence]) -> list[dict[str, Any]]:
        index: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for claim in claims:
            for number in claim.numerical_results:
                if not number.dataset:
                    continue
                # Attribute each value to the paper that owns its passage, so a comparative
                # claim carrying two numbers cannot credit both to the first paper.
                owner = next(
                    (evidence[eid].paper_id for eid in number.evidence_ids if eid in evidence),
                    claim.paper_ids[0] if claim.paper_ids else "",
                )
                index[(number.metric.lower(), number.dataset.lower())].append(
                    {
                        "claim_id": claim.claim_id,
                        "paper_id": owner,
                        "value": number.value,
                        "unit": number.unit,
                        "metric": number.metric,
                        "dataset": number.dataset,
                        "evidence_ids": number.evidence_ids,
                    }
                )
        contradictions: list[dict[str, Any]] = []
        for (metric, dataset), entries in index.items():
            # One entry per (paper, value): the same number often appears in several claims.
            unique: dict[tuple[str, float], dict[str, Any]] = {}
            for entry in entries:
                unique.setdefault((entry["paper_id"], entry["value"]), entry)
            papers = {paper_id for paper_id, _ in unique}
            if len(papers) < 2:
                continue
            values = [value for _, value in unique]
            high, low = max(values), min(values)
            if low > 0 and (high - low) / low > CONTRADICTION_RELATIVE_DIFF:
                contradictions.append(
                    {
                        "metric": metric,
                        "dataset": dataset,
                        "values": values,
                        "claim_ids": sorted({entry["claim_id"] for entry in unique.values()}),
                        "evidence_ids": sorted({eid for entry in unique.values() for eid in entry["evidence_ids"]}),
                        "description": (
                            f"Conflicting {metric} values on {dataset}: "
                            + ", ".join(f"{value:g} ({paper_id})" for paper_id, value in unique)
                        ),
                    }
                )
        return contradictions

    # -------------------------------------------------------------------- judge
    def _judge(
        self,
        claim: Claim,
        check,
        evidence: dict[str, Evidence],
        engine: ComparisonEngine,
        contradictions: list[dict[str, Any]],
    ) -> ClaimVerification:
        cited = [evidence[eid] for eid in claim.evidence_ids if eid in evidence]
        reason_parts: list[str] = []
        checks: list[str] = ["citation_resolution", "page_reference", "numeric_presence", "support_overlap"]

        if check.missing_evidence_ids:
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.UNSUPPORTED,
                reason=(
                    "Claim cites evidence IDs that do not exist in the retrieved evidence: "
                    + ", ".join(check.missing_evidence_ids)
                    + ". The citation validator rejects fabricated references."
                ),
                supporting_evidence_ids=[eid for eid in claim.evidence_ids if eid in evidence],
                suggested_correction=None,
                recommended_action=RoutingDecision.REQUEST_REVISION,
                checks=checks,
                original_text=claim.text,
            )

        if not claim.evidence_ids:
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.UNSUPPORTED,
                reason="Claim contains no evidence citation and therefore cannot be traced to a source.",
                recommended_action=RoutingDecision.REQUEST_REVISION,
                checks=checks,
                original_text=claim.text,
            )

        if not check.page_ok:
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.UNSUPPORTED,
                reason=" ".join(check.page_issues),
                supporting_evidence_ids=claim.evidence_ids,
                recommended_action=RoutingDecision.REQUEST_REVISION,
                checks=checks,
                original_text=claim.text,
            )

        if not check.numeric_ok:
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.UNSUPPORTED,
                reason="Numerical verification failed: " + "; ".join(check.number_issues),
                supporting_evidence_ids=claim.evidence_ids,
                recommended_action=RoutingDecision.REQUEST_REVISION,
                checks=checks + ["value_present_in_passage"],
                original_text=claim.text,
            )

        # Contradiction detection for this claim's reported numbers.
        numeric_contradictions = [
            item
            for item in contradictions
            if claim.claim_id in item["claim_ids"]
            and any(
                (number.metric.lower(), (number.dataset or "").lower()) == (item["metric"], item["dataset"])
                for number in claim.numerical_results
            )
        ]
        if numeric_contradictions:
            item = numeric_contradictions[0]
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.CONTRADICTORY,
                reason=(
                    f"Contradictory evidence detected under matching conditions: {item['description']}. "
                    "Both values are preserved; the system does not choose one arbitrarily."
                ),
                supporting_evidence_ids=claim.evidence_ids,
                conflicting_evidence_ids=[eid for eid in item["evidence_ids"] if eid not in claim.evidence_ids],
                suggested_correction=None,
                recommended_action=RoutingDecision.ESCALATE_TO_HUMAN,
                checks=checks + ["contradiction_detection"],
                original_text=claim.text,
            )

        # Superiority language across papers with differing experimental conditions.
        if (
            claim.kind == ClaimKind.PUBLISHED_FINDING
            and contains_superiority_language(claim.text)
            and len(claim.paper_ids) >= 2
        ):
            assessment = engine.assess_claim(claim, evidence)
            if assessment.level != Comparability.DIRECTLY_COMPARABLE:
                reason = claim.comparability_reason or engine.assess_claim(claim, evidence).reason
                return ClaimVerification(
                    claim_id=claim.claim_id,
                    status=VerificationStatus.UNSUPPORTED,
                    reason=(
                        "Superiority claim is not supported: a higher reported value does not establish "
                        f"that one method is better. {reason}"
                    ),
                    supporting_evidence_ids=claim.evidence_ids,
                    suggested_correction=self._superiority_correction(claim, evidence, reason),
                    recommended_action=RoutingDecision.REQUEST_REVISION,
                    checks=checks + ["comparability_basis"],
                    original_text=claim.text,
                )

        # Interpretation claims are editorial by design: they must be cited and must not
        # carry unverifiable numbers, but they are not required to restate a passage.
        if claim.kind == ClaimKind.INTERPRETATION:
            if check.support_ratio < 0.08:
                return ClaimVerification(
                    claim_id=claim.claim_id,
                    status=VerificationStatus.UNSUPPORTED,
                    reason=(
                        "Interpretive claim has no meaningful connection to its cited passages "
                        f"(lexical support {check.support_ratio:.0%})."
                    ),
                    supporting_evidence_ids=claim.evidence_ids,
                    recommended_action=RoutingDecision.REQUEST_REVISION,
                    checks=checks + ["interpretation_label"],
                    original_text=claim.text,
                )
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.VERIFIED,
                reason=(
                    "Labelled as AI interpretation (not a published finding); all citations resolve and no "
                    "unverified number is asserted."
                ),
                supporting_evidence_ids=claim.evidence_ids,
                recommended_action=RoutingDecision.APPROVE,
                checks=checks + ["interpretation_label"],
                original_text=claim.text,
            )

        # Absolute language that the evidence cannot support.
        if contains_overclaim_language(claim.text) and claim.kind != ClaimKind.INTERPRETATION:
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.UNSUPPORTED,
                reason=(
                    "Claim uses absolute language ('universally', 'proves', 'guarantees') that the cited "
                    "evidence does not support."
                ),
                supporting_evidence_ids=claim.evidence_ids,
                suggested_correction=None,
                recommended_action=RoutingDecision.REQUEST_REVISION,
                checks=checks + ["overclaim_language"],
                original_text=claim.text,
            )

        # Direct support overlap between claim text and cited passages.
        if check.support_ratio < SUPPORT_PARTIAL:
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.UNSUPPORTED,
                reason=(
                    "The cited passages do not address the claim's content "
                    f"(lexical support {check.support_ratio:.0%})."
                ),
                supporting_evidence_ids=claim.evidence_ids,
                recommended_action=RoutingDecision.REQUEST_REVISION,
                checks=checks,
                original_text=claim.text,
            )

        if check.support_ratio < SUPPORT_VERIFIED:
            reason_parts.append(
                f"Only {check.support_ratio:.0%} of the claim's terms appear in the cited passage(s); "
                "partially supported wording."
            )
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.PARTIALLY_SUPPORTED,
                reason=" ".join(reason_parts),
                supporting_evidence_ids=claim.evidence_ids,
                recommended_action=RoutingDecision.APPROVE,
                checks=checks,
                original_text=claim.text,
            )

        assessment = engine.assess_claim(claim, evidence)
        if len(claim.paper_ids) >= 2 and assessment.level == Comparability.NOT_DIRECTLY_COMPARABLE:
            return ClaimVerification(
                claim_id=claim.claim_id,
                status=VerificationStatus.NOT_COMPARABLE,
                reason=f"Both values are correctly cited but not directly comparable: {assessment.reason}",
                supporting_evidence_ids=claim.evidence_ids,
                recommended_action=RoutingDecision.APPROVE,
                checks=checks + ["comparability"],
                original_text=claim.text,
            )

        return ClaimVerification(
            claim_id=claim.claim_id,
            status=VerificationStatus.VERIFIED,
            reason=(
                f"Citations resolve, every reported value appears in the cited passage, and "
                f"{check.support_ratio:.0%} of the claim's terms are supported by the evidence."
            ),
            supporting_evidence_ids=claim.evidence_ids,
            recommended_action=RoutingDecision.APPROVE,
            checks=checks,
            original_text=claim.text,
        )

    @staticmethod
    def _superiority_correction(claim: Claim, evidence: dict[str, Evidence], reason: str) -> str:
        first, second = None, None
        for number in claim.numerical_results:
            if number.evidence_ids:
                first = second or number
                second = number
        if len(claim.numerical_results) >= 2:
            a, b = claim.numerical_results[0], claim.numerical_results[1]
            return (
                f"{a.metric.capitalize()} of {_format_value(a.value, a.unit)}"
                + (f" on {a.dataset}" if a.dataset else "")
                + f" and {_format_value(b.value, b.unit)}"
                + (f" on {b.dataset}" if b.dataset else "")
                + " are reported under each paper's own experimental conditions. "
                + f"The higher value does not establish superiority, because {reason[0].lower() + reason[1:]}"
                + " Direct superiority cannot be established from these reported results."
            )
        return (
            "The cited evidence does not establish that one method is superior. "
            "Reported results should be compared only under a shared dataset, metric and evaluation protocol."
        )

    # --------------------------------------------------------------- semantic LLM
    def _semantic_pass(self, claims: list[Claim], verdicts: list[ClaimVerification], evidence: dict[str, Evidence]) -> str:
        if self.context.provider.name == "mock":
            return "Deterministic offline engine: semantic review limited to rule-based checks (no LLM called)."
        payload_claims = []
        for claim, verdict in zip(claims, verdicts):
            payload_claims.append(
                {
                    "claim_id": claim.claim_id,
                    "text": claim.text,
                    "kind": claim.kind.value,
                    "evidence": [
                        {
                            "evidence_id": eid,
                            "page": evidence[eid].page_number,
                            "section": evidence[eid].section,
                            "passage": evidence[eid].passage[:1200],
                        }
                        for eid in claim.evidence_ids
                        if eid in evidence
                    ],
                    "deterministic_status": verdict.status.value,
                }
            )
        try:
            from schemas.models import StructuredVerdict

            result = self.context.provider.complete_json(
                "verification",
                StructuredVerdict,
                {"deterministic_verdicts": [v.model_dump() for v in verdicts]},
                system=load_prompt("verification_agent"),
                user=(
                    "Review each claim against its cited passages. Return JSON "
                    '{"verdicts": [{"claim_id": "...", "status": "VERIFIED|PARTIALLY_SUPPORTED|UNSUPPORTED", '
                    '"reason": "..."}]}.\n\n' + __import__("json").dumps(payload_claims, indent=1)[:12000]
                ),
            )
            applied = 0
            by_id = {verdict.claim_id: verdict for verdict in verdicts}
            downgrades = {VerificationStatus.UNSUPPORTED: 0, VerificationStatus.PARTIALLY_SUPPORTED: 1}
            for item in result.verdicts:
                claim_id = str(item.get("claim_id", ""))
                verdict = by_id.get(claim_id)
                if not verdict:
                    continue
                try:
                    new_status = VerificationStatus(str(item.get("status", "")))
                except ValueError:
                    continue
                # The LLM can only lower confidence, never raise it.
                if new_status in (VerificationStatus.UNSUPPORTED, VerificationStatus.PARTIALLY_SUPPORTED):
                    if verdict.status == VerificationStatus.VERIFIED and new_status == VerificationStatus.PARTIALLY_SUPPORTED:
                        verdict.status = VerificationStatus.PARTIALLY_SUPPORTED
                        verdict.reason += f" LLM semantic review: {item.get('reason', 'partially supported')}"
                        verdict.semantic_review = str(item.get("reason", ""))
                        applied += 1
                verdict.semantic_review = verdict.semantic_review or str(item.get("reason", ""))
            return f"LLM semantic review applied ({self.context.provider.model}); {applied} claim(s) downgraded."
        except Exception as exc:  # graceful degradation
            return f"LLM semantic review unavailable ({str(exc)[:160]}); deterministic checks used."

    # -------------------------------------------------------------------- run
    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        started = self.timer()
        claims = claim_list(state)
        evidence = evidence_map(state)
        engine = ComparisonEngine()
        revisions = int(state.get("revision_count", 0))
        retrieval_attempts = int(state.get("retrieval_attempt_count", 0))
        validator = CitationValidator(evidence)

        contradictions = self._find_contradictions(claims, evidence)
        verdicts: list[ClaimVerification] = []
        for claim in claims:
            check = validator.check_claim(claim)
            verdicts.append(self._judge(claim, check, evidence, engine, contradictions))

        semantic_note = self._semantic_pass(claims, verdicts, evidence)

        # Aggregate routing (bounded by configured limits).
        statuses = [verdict.status for verdict in verdicts]
        approved_ids = [
            verdict.claim_id
            for verdict in verdicts
            if verdict.status in {VerificationStatus.VERIFIED, VerificationStatus.PARTIALLY_SUPPORTED, VerificationStatus.NOT_COMPARABLE}
        ]
        revision_instructions = [
            f"{verdict.claim_id}: {verdict.reason}"
            + (f" | Suggested correction: {verdict.suggested_correction}" if verdict.suggested_correction else "")
            for verdict in verdicts
            if verdict.status in {VerificationStatus.UNSUPPORTED, VerificationStatus.CONTRADICTORY}
        ]
        evidence_requests = list(state.get("retrieval_requests", []))
        if state.get("insufficient_evidence"):
            evidence_requests.append(state.get("user_query", ""))
        for contradiction in contradictions:
            evidence_requests.append(
                f"{contradiction['metric']} on {contradiction['dataset']} reconciliation (conflicting reported values)"
            )
        evidence_requests = list(dict.fromkeys(item for item in evidence_requests if item))

        if any(status == VerificationStatus.CONTRADICTORY for status in statuses):
            routing = RoutingDecision.ESCALATE_TO_HUMAN
        elif any(status == VerificationStatus.HUMAN_REVIEW_REQUIRED for status in statuses):
            routing = RoutingDecision.ESCALATE_TO_HUMAN
        elif any(status == VerificationStatus.UNSUPPORTED for status in statuses):
            routing = RoutingDecision.REQUEST_REVISION if revisions < self.context.settings.max_revisions else RoutingDecision.ESCALATE_TO_HUMAN
        elif not claims or not evidence:
            routing = (
                RoutingDecision.REQUEST_MORE_EVIDENCE
                if retrieval_attempts < self.context.settings.max_retrieval_attempts
                else RoutingDecision.ESCALATE_TO_HUMAN
            )
        elif state.get("insufficient_evidence"):
            # Targeted retrieval first; escalate when the bounded attempts are exhausted.
            routing = (
                RoutingDecision.REQUEST_MORE_EVIDENCE
                if retrieval_attempts < self.context.settings.max_retrieval_attempts
                else RoutingDecision.ESCALATE_TO_HUMAN
            )
        else:
            routing = RoutingDecision.APPROVE

        not_comparable = [
            {
                "claim_id": verdict.claim_id,
                "reason": verdict.reason,
                "evidence_ids": verdict.supporting_evidence_ids,
                "text": verdict.original_text,
            }
            for verdict in verdicts
            if verdict.status == VerificationStatus.NOT_COMPARABLE
        ]

        history = list(state.get("verification_history", []))
        history.append(
            {
                "iteration": revisions,
                "routing": routing.value,
                "statuses": {status.value: statuses.count(status) for status in set(statuses)},
                "verifications": [
                    {
                        "claim_id": verdict.claim_id,
                        "status": verdict.status.value,
                        "reason": verdict.reason,
                        "original_text": verdict.original_text,
                        "suggested_correction": verdict.suggested_correction,
                        "supporting_evidence_ids": verdict.supporting_evidence_ids,
                    }
                    for verdict in verdicts
                ],
                "rejected": [
                    {
                        "claim_id": verdict.claim_id,
                        "status": verdict.status.value,
                        "reason": verdict.reason,
                        "original_text": verdict.original_text,
                        "suggested_correction": verdict.suggested_correction,
                    }
                    for verdict in verdicts
                    if verdict.status in {VerificationStatus.UNSUPPORTED, VerificationStatus.CONTRADICTORY}
                ],
            }
        )

        summary = (
            f"{len(verdicts)} claims reviewed: "
            + ", ".join(
                f"{status}: {count}" for status, count in VerificationReport(verifications=verdicts).status_counts().items() if count
            )
            + f". Routing: {routing.value}."
        )
        if contradictions:
            summary += f" {len(contradictions)} contradiction(s) require human review."

        report = VerificationReport(
            verifications=verdicts,
            routing=routing,
            summary=summary,
            revision_instructions=revision_instructions,
            evidence_requests=evidence_requests,
            contradictions=contradictions,
            not_comparable=not_comparable,
            approved_claim_ids=approved_ids,
        )

        self.context.repo.save_claims(
            self.context.run_id, claims, {verdict.claim_id: verdict for verdict in verdicts}
        )

        entry = self.log(
            status="warning" if routing != RoutingDecision.APPROVE else "success",
            input_summary=f"claims={len(claims)} evidence={len(evidence)} revision={revisions} attempt={retrieval_attempts}",
            output_summary=f"{summary} {semantic_note}",
            duration_ms=self.elapsed_ms(started),
            evidence_ids=[eid for verdict in verdicts for eid in verdict.supporting_evidence_ids][:60],
            routing_decision=routing.value,
            revision_count=revisions,
            details={
                "statuses": VerificationReport(verifications=verdicts).status_counts(),
                "contradictions": contradictions,
                "rejected": [
                    {
                        "claim_id": verdict.claim_id,
                        "reason": verdict.reason,
                        "original": verdict.original_text,
                        "correction": verdict.suggested_correction,
                    }
                    for verdict in verdicts
                    if verdict.status in {VerificationStatus.UNSUPPORTED, VerificationStatus.CONTRADICTORY}
                ],
                "semantic_review": semantic_note,
                "checks": sorted({check for verdict in verdicts for check in verdict.checks}),
            },
        )
        return {
            "verification": report.model_dump(mode="json"),
            "routing": routing.value,
            "contradictions": contradictions,
            "not_comparable": not_comparable,
            "revision_instructions": report.revision_instructions,
            "retrieval_requests": evidence_requests if routing == RoutingDecision.REQUEST_MORE_EVIDENCE else [],
            "verification_history": history,
            "agent_logs": append_log(state.get("agent_logs"), entry),
        }
