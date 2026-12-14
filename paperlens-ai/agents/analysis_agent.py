"""Agent 2 — Analysis Agent.

Builds an evidence-grounded comparison.  Every factual claim cites evidence IDs, every
number carries metric/value/unit/dataset/context, unpublished or missing information is
marked explicitly, and published findings are kept separate from interpretation.
"""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, append_log
from rag.retriever import DEFAULT_DIMENSIONS, DIMENSION_QUERY_HINTS
from schemas.models import (
    Claim,
    ClaimKind,
    Comparability,
    DocumentMeta,
    Evidence,
    NarrativeOut,
    NumericalResult,
    VerificationReport,
    VerificationStatus,
)
from services.comparison_engine import DIMENSION_LABELS, NOT_REPORTED, ComparisonEngine
from services.evidence_extraction import (
    best_sentences,
    detect_datasets,
    detect_methods,
    extract_numerical_results,
    term_overlap,
    tokens,
    trim_quote,
)
from services.prompts import load_prompt
from workflows.state import (
    claim_list,
    dump_claims,
    evidence_list,
    verification_from_state,
)

MAX_CLAIMS = 60


def short_title(title: str, limit: int = 80) -> str:
    return title if len(title) <= limit else title[: limit - 1] + "…"


def format_number(number: NumericalResult) -> str:
    unit = number.unit or ""
    return f"{number.value:g}{unit}"


class AnalysisAgent(BaseAgent):
    name = "Analysis Agent"
    description = "Compares objectives, methods, datasets, metrics and results from retrieved evidence."

    # ---------------------------------------------------------------- scoring
    @staticmethod
    def _dimension_score(item: Evidence, dimension: str) -> float:
        hint = tokens(DIMENSION_QUERY_HINTS.get(dimension, dimension.replace("_", " ")))
        overlap = len(hint & tokens(item.passage)) / max(1, len(hint))
        section_bonus = 0.0
        label = DIMENSION_LABELS.get(dimension, dimension).lower().split(" /")[0]
        if item.section and label.split()[0] in item.section.lower():
            section_bonus = 1.2
        return round(overlap * 3 + item.score + section_bonus, 4)

    def _select(self, paper_evidence: list[Evidence], dimension: str, limit: int = 2) -> list[Evidence]:
        if not paper_evidence:
            return []
        ranked = sorted(
            paper_evidence,
            key=lambda item: (self._dimension_score(item, dimension), item.score),
            reverse=True,
        )
        chosen = [item for item in ranked[:limit] if self._dimension_score(item, dimension) > 0.05]
        return chosen or ranked[:1]

    # ------------------------------------------------------------------ text
    def _claim_text(self, meta: DocumentMeta, dimension: str, chosen: list[Evidence]) -> tuple[str, list[NumericalResult]]:
        title = short_title(meta.title)
        label = DIMENSION_LABELS.get(dimension, dimension)
        passages = " ".join(item.passage for item in chosen)
        numbers: list[NumericalResult] = []
        for item in chosen:
            numbers.extend(extract_numerical_results(item.passage, evidence_id=item.evidence_id))
        deduped: list[NumericalResult] = []
        seen: set[tuple[str, float]] = set()
        for number in numbers:
            key = (number.metric, number.value)
            if key in seen:
                continue
            seen.add(key)
            deduped.append(number)

        if dimension == "reported_results" and deduped:
            parts = "; ".join(
                f"{n.metric} = {format_number(n)}" + (f" on {n.dataset}" if n.dataset else "")
                for n in deduped[:3]
            )
            context_note = "" if any(n.dataset for n in deduped) else " The dataset is not stated in the retrieved passage."
            return f"{title} reports {parts}.{context_note}", deduped[:3]

        if dimension == "methodology":
            methods = detect_methods(passages)
            if methods:
                quote = trim_quote(best_sentences(chosen[0].passage, dimension)[0])
                return f"{title} uses {', '.join(methods[:3])}: “{quote}”", []

        if dimension == "dataset":
            datasets = detect_datasets(passages)
            if datasets:
                quote = trim_quote(best_sentences(chosen[0].passage, dimension)[0])
                return f"{title} evaluates on {', '.join(datasets)}: “{quote}”", []

        quote = trim_quote(best_sentences(chosen[0].passage, dimension)[0])
        # Only result-shaped dimensions carry numerical values; attaching numbers to an
        # objective or limitations statement would misrepresent the source.
        numeric_dimensions = {"reported_results", "evaluation_metrics", "dataset_size"}
        numbers_out = deduped[:2] if dimension in numeric_dimensions else []
        return f"{title} — {label}: “{quote}”", numbers_out

    # --------------------------------------------------------------- builders
    def _per_paper_claims(
        self,
        papers: dict[str, DocumentMeta],
        evidence: list[Evidence],
        dimensions: list[str],
        next_id,
    ) -> list[Claim]:
        claims: list[Claim] = []
        for paper_id, meta in papers.items():
            paper_evidence = [item for item in evidence if item.paper_id == paper_id]
            if not paper_evidence:
                continue
            for dimension in dimensions:
                chosen = self._select(paper_evidence, dimension)
                if not chosen:
                    continue
                text, numbers = self._claim_text(meta, dimension, chosen)
                if not text.strip():
                    continue
                claims.append(
                    Claim(
                        claim_id=next_id(),
                        text=text,
                        dimension=dimension,
                        kind=ClaimKind.PUBLISHED_FINDING,
                        evidence_ids=[item.evidence_id for item in chosen],
                        paper_ids=[paper_id],
                        numerical_results=numbers,
                        origin="analysis_agent",
                    )
                )
                if len(claims) >= MAX_CLAIMS:
                    return claims
        return claims

    def _comparative_claims(
        self,
        papers: dict[str, DocumentMeta],
        per_paper_claims: list[Claim],
        next_id,
    ) -> list[Claim]:
        engine = ComparisonEngine()
        grouped: dict[str, list[tuple[str, DocumentMeta, NumericalResult]]] = {}
        for claim in per_paper_claims:
            if claim.kind != ClaimKind.PUBLISHED_FINDING or not claim.paper_ids:
                continue
            paper_id = claim.paper_ids[0]
            for number in claim.numerical_results:
                grouped.setdefault(number.metric.lower(), []).append((paper_id, papers[paper_id], number))

        claims: list[Claim] = []
        for metric, items in grouped.items():
            by_paper: dict[str, tuple[str, DocumentMeta, NumericalResult]] = {}
            for paper_id, meta, number in sorted(items, key=lambda row: row[2].value, reverse=True):
                by_paper.setdefault(paper_id, (paper_id, meta, number))
            if len(by_paper) < 2:
                continue
            ordered = list(by_paper.values())[:3]
            assessment = engine.assess_results([(paper_id, number) for paper_id, _, number in ordered])
            first_pid, first_meta, first_number = ordered[0]
            second_pid, second_meta, second_number = ordered[1]
            text = (
                f"{short_title(first_meta.title)} reports {first_number.metric} {format_number(first_number)}"
                + (f" on {first_number.dataset}" if first_number.dataset else " on an unspecified dataset")
                + f", while {short_title(second_meta.title)} reports {second_number.metric} "
                + f"{format_number(second_number)}"
                + (f" on {second_number.dataset}" if second_number.dataset else " on an unspecified dataset")
                + ". "
            )
            if assessment.level == Comparability.NOT_DIRECTLY_COMPARABLE:
                text += f"A direct comparison is not valid because {assessment.reason[0].lower() + assessment.reason[1:]}"
            elif assessment.level == Comparability.PARTIALLY_COMPARABLE:
                text += f"These values are only partially comparable: {assessment.reason}"
            else:
                text += "Both values refer to the same dataset and metric."
            claims.append(
                Claim(
                    claim_id=next_id(),
                    text=text.strip(),
                    dimension="reported_results",
                    kind=ClaimKind.PUBLISHED_FINDING,
                    evidence_ids=list(dict.fromkeys(first_number.evidence_ids + second_number.evidence_ids)),
                    paper_ids=[first_pid, second_pid],
                    numerical_results=[first_number, second_number],
                    comparability=assessment.level,
                    comparability_reason=assessment.reason,
                    origin="analysis_agent",
                )
            )
            if len(claims) >= 3:
                break
        return claims

    def _interpretation_claim(self, claims: list[Claim], next_id) -> Claim | None:
        with_numbers = [claim for claim in claims if claim.numerical_results and len(claim.paper_ids) >= 1]
        if len(with_numbers) < 2:
            return None
        evidence_ids: list[str] = []
        for claim in with_numbers[:3]:
            evidence_ids.extend(claim.evidence_ids)
        return Claim(
            claim_id=next_id(),
            text=(
                "Interpretation (not a published finding): the reported values above restate each paper's own "
                "experimental results. They do not by themselves establish that one method is better than another, "
                "because dataset, protocol and metric definitions may differ."
            ),
            dimension="reported_results",
            kind=ClaimKind.INTERPRETATION,
            evidence_ids=list(dict.fromkeys(evidence_ids))[:6],
            paper_ids=list(dict.fromkeys(pid for claim in with_numbers[:3] for pid in claim.paper_ids)),
            numerical_results=[],
            comparability=Comparability.PARTIALLY_COMPARABLE,
            comparability_reason="Interpretive summary of cited results.",
            origin="analysis_agent",
        )

    # ------------------------------------------------------------ injections
    def _fault_claims(
        self,
        faults: list[str],
        per_paper_claims: list[Claim],
        papers: dict[str, DocumentMeta],
        next_id,
    ) -> list[Claim]:
        """Deliberately flawed drafts used by the controlled demonstration scenarios.

        These are injected only into the *draft*; the Verification Agent must catch
        them and the correction is produced by the real revision loop.
        """
        claims: list[Claim] = []
        numeric_claims = [claim for claim in per_paper_claims if claim.numerical_results]
        if "unsupported_superiority" in faults:
            # One representative claim per paper, highest reported value first.
            by_paper: dict[str, Claim] = {}
            for claim in sorted(numeric_claims, key=lambda item: item.numerical_results[0].value, reverse=True):
                if claim.paper_ids:
                    by_paper.setdefault(claim.paper_ids[0], claim)
            if len(by_paper) >= 2:
                winner, loser = list(by_paper.values())[:2]
                winner_meta = papers.get(winner.paper_ids[0])
                loser_meta = papers.get(loser.paper_ids[0])
                if winner_meta and loser_meta:
                    number_w = winner.numerical_results[0]
                    number_l = loser.numerical_results[0]
                    claims.append(
                        Claim(
                            claim_id=next_id(),
                            text=(
                                f"{short_title(winner_meta.title)} is universally superior to "
                                f"{short_title(loser_meta.title)}: it reports {number_w.metric} "
                                f"{format_number(number_w)} versus {format_number(number_l)}, proving it is the "
                                "better method in all settings."
                            ),
                            dimension="reported_results",
                            kind=ClaimKind.PUBLISHED_FINDING,
                            evidence_ids=list(dict.fromkeys(winner.evidence_ids + loser.evidence_ids)),
                            paper_ids=[winner.paper_ids[0], loser.paper_ids[0]],
                            numerical_results=[number_w, number_l],
                            origin="analysis_agent_fault_injection",
                        )
                    )
        if "invalid_citation" in faults and numeric_claims:
            base = numeric_claims[0]
            claims.append(
                Claim(
                    claim_id=next_id(),
                    text=(
                        f"An additional study confirms that {short_title(papers[base.paper_ids[0]].title)} generalises "
                        "to all intrusion-detection datasets with 99.9% accuracy."
                    ),
                    dimension="reported_results",
                    kind=ClaimKind.PUBLISHED_FINDING,
                    evidence_ids=["EV-INVALID-9999"],
                    paper_ids=list(base.paper_ids),
                    numerical_results=[],
                    origin="analysis_agent_fault_injection",
                )
            )
        return claims

    # ------------------------------------------------------------------- run
    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        started = self.timer()
        papers = self.context.papers
        evidence = evidence_list(state)
        dimensions = list(state.get("research_dimensions") or DEFAULT_DIMENSIONS)
        revision_count = int(state.get("revision_count", 0))
        next_counter = {"n": 0}

        def next_id() -> str:
            next_counter["n"] += 1
            return f"CLM-{self.context.run_tag}-{next_counter['n']:03d}"

        previous_claims = claim_list(state)
        verification = verification_from_state(state)
        rejected: dict[str, Any] = {}
        if verification:
            for item in verification.verifications:
                if item.status in {VerificationStatus.UNSUPPORTED, VerificationStatus.CONTRADICTORY}:
                    rejected[item.claim_id] = item

        claims: list[Claim] = []
        corrected: list[Claim] = []

        # 1. Corrections requested by the Verification Agent (real revision loop).
        previous_by_id = {claim.claim_id: claim for claim in previous_claims}
        for claim_id, verdict in rejected.items():
            original = previous_by_id.get(claim_id)
            if not original or not verdict.suggested_correction:
                continue
            corrected_text = verdict.suggested_correction.strip()
            if not corrected_text:
                continue
            is_interpretation = any(
                marker in corrected_text.lower()
                for marker in ("cannot be established", "not directly comparable", "interpretation", "does not establish")
            )
            corrected_claim = Claim(
                claim_id=next_id(),
                text=corrected_text,
                dimension=original.dimension,
                kind=ClaimKind.INTERPRETATION if is_interpretation else ClaimKind.PUBLISHED_FINDING,
                evidence_ids=list(dict.fromkeys(original.evidence_ids)),
                paper_ids=list(original.paper_ids),
                numerical_results=list(original.numerical_results),
                comparability=original.comparability
                or (Comparability.NOT_DIRECTLY_COMPARABLE if is_interpretation else None),
                comparability_reason=original.comparability_reason or verdict.reason,
                origin="analysis_agent_revision",
                revised_from=original.claim_id,
                revision_note=verdict.reason,
            )
            corrected.append(corrected_claim)
            claims.append(corrected_claim)

        # 2. Fresh per-paper claims from evidence (always regenerated).
        per_paper_claims = self._per_paper_claims(papers, evidence, dimensions, next_id)
        claims.extend(per_paper_claims)

        # 3. Comparative + interpretive claims on the first pass only; on revision the
        #    corrected claims replace them so no rejected statement is reintroduced.
        if revision_count == 0:
            comparative = self._comparative_claims(papers, per_paper_claims, next_id)
            claims.extend(comparative)
            interpretation = self._interpretation_claim(comparative, next_id)
            if interpretation:
                claims.append(interpretation)
            faults = list(state.get("fault_injections", []))
            if faults:
                claims.extend(self._fault_claims(faults, per_paper_claims, papers, next_id))

        # 4. Narrows the record of rejected claims kept in state.
        rejected_dump = [previous_by_id[cid].model_dump(mode="json") for cid in rejected if cid in previous_by_id]

        engine = ComparisonEngine()
        evidence_index = {item.evidence_id: item for item in evidence}
        for claim in claims:
            if claim.paper_ids and len(claim.paper_ids) >= 2:
                assessment = engine.assess_claim(claim, evidence_index)
                claim.comparability = claim.comparability or assessment.level
                claim.comparability_reason = claim.comparability_reason or assessment.reason
        matrix = engine.build_matrix(claims, evidence_index, papers, dimensions)

        points = [claim.text for claim in claims if claim.kind == ClaimKind.PUBLISHED_FINDING][:10]
        narrative = ""
        if points:
            try:
                narrative_out = self.context.provider.complete_json(
                    "narrative",
                    NarrativeOut,
                    {"title": "Draft comparison summary", "points": points},
                    system=load_prompt("analysis_agent"),
                    user=(
                        "Summarise the following evidence-grounded draft claims in 3-5 sentences without adding "
                        "new facts:\n" + "\n".join(f"- {point}" for point in points)
                    ),
                )
                narrative = narrative_out.narrative.strip()
            except Exception as exc:  # graceful degradation
                narrative = "Comparison summary unavailable (LLM error): " + str(exc)[:200]

        revision_history = list(state.get("revision_history", []))
        if revision_count > 0:
            revision_history.append(
                {
                    "iteration": revision_count,
                    "corrected_claims": [claim.claim_id for claim in corrected],
                    "retained_from_previous": [claim.claim_id for claim in corrected],
                    "notes": [verdict.reason for verdict in rejected.values()],
                    "dropped_claims": [
                        cid for cid in rejected if cid not in {c.revised_from for c in corrected}
                    ],
                }
            )

        self.context.repo.save_claims(self.context.run_id, claims)

        entry = self.log(
            status="success",
            input_summary=(
                f"evidence={len(evidence)} papers={len(papers)} revision={revision_count} "
                f"feedback={'yes' if rejected else 'none'}"
            ),
            output_summary=(
                f"{len(claims)} draft claims ({sum(1 for c in claims if c.kind == ClaimKind.PUBLISHED_FINDING)} "
                f"published, {sum(1 for c in claims if c.kind == ClaimKind.INTERPRETATION)} interpretation, "
                f"{len(corrected)} corrected)"
            ),
            duration_ms=self.elapsed_ms(started),
            evidence_ids=[evidence_id for claim in claims for evidence_id in claim.evidence_ids][:60],
            revision_count=revision_count,
            details={
                "comparative_claims": [claim.claim_id for claim in claims if len(claim.paper_ids) >= 2],
                "corrected_claim_texts": [claim.text for claim in corrected],
                "matrix_dimensions": matrix.dimensions,
                "fault_injections": list(state.get("fault_injections", [])) if revision_count == 0 else [],
            },
        )
        return {
            "draft_claims": dump_claims(claims),
            "comparison_matrix": matrix.model_dump(mode="json"),
            "analysis_summary": narrative,
            "rejected_claims": rejected_dump,
            "corrected_claims": dump_claims(corrected),
            "revision_history": revision_history,
            "agent_logs": append_log(state.get("agent_logs"), entry),
        }
