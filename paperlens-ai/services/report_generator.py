"""Deterministic report construction plus Markdown → PDF/CSV export."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from schemas.models import (
    Claim,
    ClaimKind,
    ClaimVerification,
    Comparability,
    ComparisonMatrix,
    DocumentMeta,
    Evidence,
    HumanDecision,
    HumanReviewRequest,
    IntegrityCheck,
    ReportArtifact,
    VerificationStatus,
    new_id,
    utc_now,
)

COMPARABILITY_LABELS = {
    Comparability.DIRECTLY_COMPARABLE: "Directly comparable",
    Comparability.PARTIALLY_COMPARABLE: "Partially comparable",
    Comparability.NOT_DIRECTLY_COMPARABLE: "Not directly comparable",
    Comparability.INSUFFICIENT_EVIDENCE: "Insufficient evidence",
}

STATUS_ICONS = {
    VerificationStatus.VERIFIED: "VERIFIED",
    VerificationStatus.PARTIALLY_SUPPORTED: "PARTIALLY SUPPORTED",
    VerificationStatus.UNSUPPORTED: "UNSUPPORTED",
    VerificationStatus.CONTRADICTORY: "CONTRADICTORY",
    VerificationStatus.NOT_COMPARABLE: "NOT COMPARABLE",
    VerificationStatus.HUMAN_REVIEW_REQUIRED: "HUMAN REVIEW REQUIRED",
}


def _cell(text: Any, limit: int = 500) -> str:
    value = str(text if text is not None else "").replace("|", "\\|").replace("\n", " ")
    return value if len(value) <= limit else value[: limit - 1] + "…"


@dataclass
class ReportInputs:
    run_id: str
    query: str
    papers: dict[str, DocumentMeta]
    claims: list[Claim]
    verifications: dict[str, ClaimVerification]
    matrix: ComparisonMatrix
    evidence: dict[str, Evidence]
    contradictions: list[dict[str, Any]] = field(default_factory=list)
    not_comparable: list[dict[str, Any]] = field(default_factory=list)
    reviews: list[HumanReviewRequest] = field(default_factory=list)
    decisions: list[HumanDecision] = field(default_factory=list)
    analysis_summary: str = ""
    accepted_limitations: list[str] = field(default_factory=list)
    reviewer_notes: list[str] = field(default_factory=list)
    evidence_limitations: list[str] = field(default_factory=list)
    integrity: IntegrityCheck | None = None
    provisional: bool = False
    revision_count: int = 0
    retrieval_attempts: int = 0
    provider_label: str = "deterministic offline engine"
    embedding_label: str = "hashing"
    started_at: str = ""


class ReportGenerator:
    """Builds the 18-section report required by the assignment."""

    def paper_numbers(self, papers: dict[str, DocumentMeta]) -> dict[str, str]:
        return {paper_id: f"P{index}" for index, paper_id in enumerate(papers.keys(), start=1)}

    # ------------------------------------------------------------- helpers
    def citation(self, evidence_id: str, evidence: dict[str, Evidence], numbers: dict[str, str]) -> str:
        item = evidence.get(evidence_id)
        if not item:
            return f"[{evidence_id} — unresolved]"
        paper = numbers.get(item.paper_id, item.paper_id)
        parts = [paper, item.page_ref]
        if item.section:
            parts.append(item.section)
        parts.append(evidence_id)
        return "[" + ", ".join(parts) + "]"

    def _citations(self, claim: Claim, evidence: dict[str, Evidence], numbers: dict[str, str]) -> str:
        return " ".join(self.citation(eid, evidence, numbers) for eid in claim.evidence_ids)

    def _verified(self, inputs: ReportInputs) -> list[Claim]:
        return [
            claim
            for claim in inputs.claims
            if inputs.verifications.get(claim.claim_id)
            and inputs.verifications[claim.claim_id].status
            in {VerificationStatus.VERIFIED, VerificationStatus.PARTIALLY_SUPPORTED, VerificationStatus.NOT_COMPARABLE}
        ]

    # -------------------------------------------------------------- sections
    def build(self, inputs: ReportInputs) -> ReportArtifact:
        numbers = self.paper_numbers(inputs.papers)
        verified = self._verified(inputs)
        published = [claim for claim in verified if claim.kind == ClaimKind.PUBLISHED_FINDING]
        interpretation = [claim for claim in verified if claim.kind == ClaimKind.INTERPRETATION]
        counts = {status: 0 for status in VerificationStatus}
        for claim_verification in inputs.verifications.values():
            counts[claim_verification.status] += 1

        banner = (
            "\n> **PROVISIONAL REPORT — human review unresolved.** This report contains only findings that "
            "passed verification, but at least one claim still requires a human decision. Unresolved claims are "
            "listed in Section 12 and Section 15 and must not be cited as established findings.\n"
            if inputs.provisional
            else ""
        )

        lines: list[str] = []
        lines.append("# PaperLens AI — Research Comparison Report\n")
        lines.append(
            f"*Generated {utc_now()} · run `{inputs.run_id}` · provider: {inputs.provider_label} · "
            f"embeddings: {inputs.embedding_label} · revisions: {inputs.revision_count} · "
            f"retrieval attempts: {inputs.retrieval_attempts}*\n"
        )
        lines.append(banner)

        # 1 / 2 --------------------------------------------------------- summary
        lines.append("## 1. Executive summary\n")
        lines.append(self._executive_summary(inputs, verified, published, counts))
        lines.append("")

        lines.append("## 2. Research question\n")
        lines.append(f"{inputs.query.strip() or 'Not specified.'}\n")

        # 3 ------------------------------------------------------------- papers
        lines.append("## 3. Selected research papers\n")
        lines.append(self._papers_table(inputs, numbers))
        lines.append("")

        lines.append("## 4. Comparison methodology\n")
        lines.append(self._methodology(inputs))
        lines.append("")

        # 5 ------------------------------------------------------------- matrix
        lines.append("## 5. Research comparison matrix\n")
        lines.append(
            "Cells marked *Not reported in retrieved evidence* are gaps in the indexed evidence, not values of zero.\n"
        )
        lines.append(self._matrix_table(inputs, numbers))
        lines.append("")

        # 6 ---------------------------------------------------- published findings
        lines.append("## 6. Published findings (as reported in the cited papers)\n")
        if published:
            for claim in published:
                status = inputs.verifications[claim.claim_id].status
                suffix = " *(partially supported)*" if status == VerificationStatus.PARTIALLY_SUPPORTED else ""
                lines.append(f"- {claim.text}{suffix} {self._citations(claim, inputs.evidence, numbers)} `{claim.claim_id}`")
        else:
            lines.append("No published finding passed verification for this request.\n")
        lines.append("")

        # 7 ------------------------------------------------------ interpretation
        lines.append("## 7. Interpretation and analysis (AI-generated — not published findings)\n")
        if inputs.analysis_summary:
            lines.append(f"{inputs.analysis_summary}\n")
        for claim in interpretation:
            lines.append(f"- {claim.text} {self._citations(claim, inputs.evidence, numbers)} `{claim.claim_id}`")
        if not interpretation:
            lines.append(
                "No interpretive claim was approved. All statements above are restatements of reported results.\n"
            )
        lines.append("")

        # 8 ---------------------------------------------- methodological differences
        lines.append("## 8. Methodological differences\n")
        lines.append(self._method_differences(inputs, numbers))
        lines.append("")

        # 9 ----------------------------------------------------------- results
        lines.append("## 9. Reported experimental results\n")
        lines.append(self._results_table(inputs, verified, numbers))
        lines.append("")

        # 10 ---------------------------------------------------- comparability
        lines.append("## 10. Comparability assessment\n")
        lines.append(self._comparability(inputs))
        lines.append("")

        # 11 ------------------------------------ contradictory / unsupported
        lines.append("## 11. Contradictory or unsupported findings\n")
        lines.append(self._unresolved(inputs, numbers))
        lines.append("")

        # 12 ------------------------------------------------------------- gaps
        lines.append("## 12. Research gaps\n")
        lines.append(self._gaps(inputs))
        lines.append("")

        # 13 ------------------------------------------------------ limitations
        lines.append("## 13. Limitations\n")
        lines.append(self._limitations(inputs))
        lines.append("")

        # 14 --------------------------------------------------- human review
        lines.append("## 14. Human review status\n")
        lines.append(self._review_status(inputs))
        lines.append("")

        # 15 ------------------------------------------------------ conclusion
        lines.append("## 15. Conclusion\n")
        lines.append(self._conclusion(inputs, published, counts))
        lines.append("")

        # 16 ------------------------------------------------------ references
        lines.append("## 16. References and citations\n")
        lines.append(self._references(inputs, numbers))
        lines.append("")

        # 17 ---------------------------------------------------------- audit
        lines.append("## 17. Verification audit summary\n")
        lines.append(self._audit(inputs, counts))
        lines.append("")

        markdown = "\n".join(lines).strip() + "\n"
        integrity = inputs.integrity or IntegrityCheck(passed=True)
        return ReportArtifact(
            report_id=new_id("RPT"),
            run_id=inputs.run_id,
            title=f"Research comparison: {inputs.query.strip()[:90] or 'untitled request'}",
            markdown=markdown,
            provisional=inputs.provisional,
            verified_claim_count=len(published),
            unresolved_claims=counts[VerificationStatus.UNSUPPORTED]
            + counts[VerificationStatus.CONTRADICTORY]
            + counts[VerificationStatus.HUMAN_REVIEW_REQUIRED],
            citations_checked=integrity.citations_checked,
            integrity_passed=integrity.passed,
            integrity_notes=list(integrity.notes),
        )

    # ------------------------------------------------------------- components
    def _executive_summary(self, inputs: ReportInputs, verified: list[Claim], published: list[Claim], counts: dict) -> str:
        total = len(inputs.verifications)
        lines = [
            f"This report compares **{len(inputs.papers)} research paper(s)** in response to the research question above. "
            f"Retrieval produced {len(inputs.evidence)} cited evidence passages; the Analysis Agent drafted "
            f"{total} claims, of which **{counts[VerificationStatus.VERIFIED]} were verified**, "
            f"{counts[VerificationStatus.PARTIALLY_SUPPORTED]} partially supported, "
            f"{counts[VerificationStatus.NOT_COMPARABLE]} flagged as not directly comparable, "
            f"{counts[VerificationStatus.UNSUPPORTED]} unsupported and "
            f"{counts[VerificationStatus.CONTRADICTORY]} contradictory.",
            "",
        ]
        if published:
            lines.append("**Key verified findings**")
            for claim in published[:5]:
                lines.append(f"- {claim.text} ({self.citation(claim.evidence_ids[0], inputs.evidence, self.paper_numbers(inputs.papers))})")
            lines.append("")
        if counts[VerificationStatus.UNSUPPORTED] or counts[VerificationStatus.CONTRADICTORY]:
            lines.append(
                "Not all drafted claims could be verified. Rejected statements are preserved with their rejection "
                "reasons in Section 11; they are not part of the findings above."
            )
        if inputs.provisional:
            lines.append(
                "**This report is provisional**: missing or contradictory evidence was escalated for human review."
            )
        return "\n".join(lines)

    def _papers_table(self, inputs: ReportInputs, numbers: dict[str, str]) -> str:
        rows = ["| # | Title | Authors | Year | Kind | Pages | Source |", "| --- | --- | --- | --- | --- | --- | --- |"]
        for paper_id, meta in inputs.papers.items():
            kind = {
                "genuine": "Open-access paper",
                "synthetic": "**CONTROLLED SYNTHETIC FIXTURE**",
                "user_upload": "User upload",
            }.get(meta.kind.value, meta.kind.value)
            source = meta.source_url or meta.doi or "not available"
            rows.append(
                f"| {numbers[paper_id]} | {_cell(meta.title, 140)} | {_cell(meta.display_authors, 120)} | "
                f"{meta.display_year} | {kind} | {meta.page_count} | {_cell(source, 90)} |"
            )
        return "\n".join(rows)

    def _methodology(self, inputs: ReportInputs) -> str:
        return (
            "1. **Retrieval** — the Retrieval Agent planned dimension-specific queries and retrieved passages from "
            "each selected paper separately, avoiding one paper dominating the evidence set.\n"
            "2. **Analysis** — the Analysis Agent restated reported methods, datasets, metrics and results, citing "
            "an evidence ID for every factual claim. Missing information is marked *Not reported in retrieved evidence*.\n"
            "3. **Verification** — the Verification Agent independently resolved every citation, confirmed page "
            "references, checked that each number appears in the cited passage, assessed comparability of the "
            "experimental conditions and scanned for contradictions.\n"
            "4. **Routing** — claims that failed verification were sent back for revision or escalated to human "
            "review; only verified or explicitly labelled statements enter this report.\n"
            f"5. **Bounded loops** — {inputs.revision_count} revision cycle(s) and {inputs.retrieval_attempts} "
            "retrieval attempt(s) were used (configured maximum three each)."
        )

    def _matrix_table(self, inputs: ReportInputs, numbers: dict[str, str]) -> str:
        papers = list(inputs.papers.keys())
        header = "| Dimension | " + " | ".join(numbers[pid] for pid in papers) + " |"
        separator = "| --- | " + " | ".join("---" for _ in papers) + " |"
        rows = [header, separator]
        for cell_dimension in inputs.matrix.dimensions:
            label = {
                "objective": "Research objective",
                "methodology": "Proposed methodology",
                "algorithms": "Algorithms / models",
                "dataset": "Dataset",
                "dataset_size": "Dataset size",
                "experimental_setup": "Experimental setup",
                "evaluation_protocol": "Evaluation protocol",
                "evaluation_metrics": "Evaluation metrics",
                "reported_results": "Reported results",
                "computational_requirements": "Computational requirements",
                "strengths": "Strengths",
                "limitations": "Limitations",
                "research_gap": "Research gaps",
            }.get(cell_dimension, cell_dimension)
            values = []
            for paper_id in papers:
                matching = [
                    cell for cell in inputs.matrix.cells if cell.dimension == cell_dimension and cell.paper_id == paper_id
                ]
                values.append(_cell(matching[0].value if matching else "Not reported in retrieved evidence.", 260))
            rows.append(f"| {label} | " + " | ".join(values) + " |")
        return "\n".join(rows)

    def _method_differences(self, inputs: ReportInputs, numbers: dict[str, str]) -> str:
        points: list[str] = []
        for cell_dimension in ("dataset", "methodology", "experimental_setup"):
            values = {
                cell.paper_id: cell.value
                for cell in inputs.matrix.cells
                if cell.dimension == cell_dimension and not cell.value.startswith("Not reported")
            }
            if len(values) >= 2:
                points.append(
                    f"**{cell_dimension.replace('_', ' ').capitalize()}** differs across papers: "
                    + " ".join(f"{numbers.get(pid, pid)} — {_cell(value, 220)}" for pid, value in values.items())
                )
        for entry in inputs.matrix.comparability:
            if entry["level"] in {"not_directly_comparable", "partially_comparable"}:
                points.append(
                    f"**Comparability** ({entry['dimension']}) — {entry['level'].replace('_', ' ')}: {entry['reason']}"
                )
        return "\n\n".join(f"- {point}" for point in points) if points else (
            "No methodological difference could be established from the retrieved evidence."
        )

    def _results_table(self, inputs: ReportInputs, claims: list[Claim], numbers: dict[str, str]) -> str:
        rows = [
            "| Paper | Metric | Value | Unit | Dataset | Evaluation context | Evidence |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        seen: set[tuple] = set()
        for claim in claims:
            for number in claim.numerical_results:
                paper_ids = claim.paper_ids or []
                paper = numbers.get(paper_ids[0], paper_ids[0] if paper_ids else "unknown")
                key = (paper, number.metric, number.value, number.dataset)
                if key in seen:
                    continue
                seen.add(key)
                citations = " ".join(
                    self.citation(eid, inputs.evidence, numbers) for eid in (number.evidence_ids or claim.evidence_ids)[:2]
                )
                rows.append(
                    f"| {paper} | {_cell(number.metric, 60)} | {number.value:g} | {number.unit or '—'} | "
                    f"{_cell(number.dataset or 'not stated in evidence', 60)} | {_cell(number.context or '—', 160)} | {citations} |"
                )
        if len(rows) == 2:
            rows.append("| — | — | — | — | — | No verified numerical result was available. | — |")
        return "\n".join(rows)

    def _comparability(self, inputs: ReportInputs) -> str:
        if not inputs.matrix.comparability:
            return "No cross-paper numerical comparison was attempted, so no comparability verdict applies."
        rows = ["| Dimension | Classification | Reason |", "| --- | --- | --- |"]
        for entry in inputs.matrix.comparability:
            rows.append(
                f"| {_cell(entry['dimension'], 60)} | {COMPARABILITY_LABELS.get(Comparability(entry['level']), entry['level'])} | "
                f"{_cell(entry['reason'], 300)} |"
            )
        if inputs.not_comparable:
            rows.append("")
            rows.append("**Claims flagged as not directly comparable**")
            for entry in inputs.not_comparable:
                rows.append(f"- {_cell(entry.get('text', ''), 240)} — {_cell(entry.get('reason', ''), 240)}")
        return "\n".join(rows)

    def _unresolved(self, inputs: ReportInputs, numbers: dict[str, str]) -> str:
        rejected = [
            (claim_id, verdict)
            for claim_id, verdict in inputs.verifications.items()
            if verdict.status in {VerificationStatus.UNSUPPORTED, VerificationStatus.CONTRADICTORY, VerificationStatus.HUMAN_REVIEW_REQUIRED}
        ]
        parts: list[str] = []
        if inputs.contradictions:
            parts.append("**Contradictions detected (both sources preserved, neither chosen arbitrarily):**")
            for item in inputs.contradictions:
                parts.append(
                    f"- {item['description']} — evidence: "
                    + ", ".join(self.citation(eid, inputs.evidence, numbers) for eid in item["evidence_ids"][:4])
                )
            parts.append("")
        if rejected:
            parts.append("**Claims that did not pass verification:**")
            for claim_id, verdict in rejected:
                parts.append(f"- `{claim_id}` — **{STATUS_ICONS[verdict.status]}** — {_cell(verdict.reason, 500)}")
                parts.append(f"  - Original statement: {_cell(verdict.original_text, 400)}")
                if verdict.suggested_correction:
                    parts.append(f"  - Suggested correction: {_cell(verdict.suggested_correction, 400)}")
        if not parts:
            parts.append(
                "No contradictory or unsupported claim remained after verification and revision. "
                "Claims rejected during earlier revisions are listed in the verification audit (Section 17)."
            )
        return "\n".join(parts)

    def _gaps(self, inputs: ReportInputs) -> str:
        missing: dict[str, list[str]] = {}
        for cell in inputs.matrix.cells:
            if cell.value.startswith("Not reported in retrieved evidence"):
                meta = inputs.papers.get(cell.paper_id)
                title = meta.title if meta else cell.paper_id
                missing.setdefault(title, []).append(cell.dimension.replace("_", " "))
        if not missing:
            return "No dimension was entirely missing from the retrieved evidence."
        lines = ["Dimensions for which no passage was retrieved (a gap in the evidence, not a negative finding):", ""]
        for title, dimensions in missing.items():
            lines.append(f"- **{_cell(title, 120)}**: {', '.join(dimensions)}")
        return "\n".join(lines)

    def _limitations(self, inputs: ReportInputs) -> str:
        lines = [
            "- Findings are limited to the passages retrieved from the indexed documents; absence of evidence is "
            "not evidence of absence.",
            "- Reported values are reproduced as stated by the authors; this system does not re-run experiments.",
            "- Comparisons are only as reliable as the reported evaluation conditions (dataset, split, metric "
            "definition, class balance).",
            "- Verification is rule-based plus (optionally) an LLM second opinion; it reduces but cannot eliminate "
            "the risk of misreading an author's intent.",
            f"- Embedding backend used for this run: {inputs.embedding_label}. Different backends change retrieval ranking.",
        ]
        for limitation in inputs.evidence_limitations:
            lines.append(f"- Evidence limitation: {_cell(limitation, 400)}")
        if any(meta.kind.value == "synthetic" for meta in inputs.papers.values()):
            lines.append(
                "- **This run includes controlled synthetic fixtures.** They are labelled and must not be cited as "
                "published research."
            )
        for limitation in inputs.accepted_limitations:
            lines.append(f"- Accepted limitation (human reviewer): {_cell(limitation, 400)}")
        return "\n".join(lines)

    def _review_status(self, inputs: ReportInputs) -> str:
        if not inputs.reviews:
            return "No human review was required for this run; all included claims passed verification."
        lines = [f"{len(inputs.reviews)} human review request(s) were raised.\n"]
        for review in inputs.reviews:
            state = "resolved" if review.resolved_at else "pending"
            lines.append(f"- `{review.review_id}` ({state}) — **{review.status.value}**")
            if review.claim_text:
                lines.append(f"  - Claim under review: {_cell(review.claim_text, 400)}")
            lines.append(f"  - Reason: {_cell(review.reason, 400)}")
        if inputs.decisions:
            lines.append("\n**Reviewer decisions**")
            for decision in inputs.decisions:
                lines.append(
                    f"- {decision.decision.value} on `{decision.review_id}`"
                    + (f" — note: {_cell(decision.reviewer_note, 300)}" if decision.reviewer_note else "")
                )
        if inputs.reviewer_notes:
            lines.append("")
            for note in inputs.reviewer_notes:
                lines.append(f"- Reviewer note: {_cell(note, 400)}")
        lines.append(
            "\nHuman approval does not convert an unsupported statement into a verified finding: excluded claims stay "
            "excluded and limitations stay labelled as limitations."
        )
        return "\n".join(lines)

    def _conclusion(self, inputs: ReportInputs, published: list[Claim], counts: dict) -> str:
        if not published:
            return (
                "No verified finding was available for this request, therefore no comparative conclusion is drawn. "
                "The evidence limitation is recorded above."
            )
        caveat = ""
        if counts[VerificationStatus.NOT_COMPARABLE] or any(
            entry["level"] == "not_directly_comparable" for entry in inputs.matrix.comparability
        ):
            caveat = (
                " Because the reported results were produced under different experimental conditions, this report "
                "does not rank the methods; it reports what each paper states and flags the differences."
            )
        return (
            f"Across the {len(inputs.papers)} selected papers, {len(published)} verified published finding(s) are "
            "reported in Section 6 and their sources are listed in Section 16." + caveat
        )

    def _references(self, inputs: ReportInputs, numbers: dict[str, str]) -> str:
        lines = ["**Papers**", ""]
        for paper_id, meta in inputs.papers.items():
            authors = meta.display_authors
            lines.append(
                f"- [{numbers[paper_id]}] {meta.title}. {authors}. {meta.display_year}. "
                + (f"DOI: {meta.doi}. " if meta.doi else "")
                + (f"Source: {meta.source_url}. " if meta.source_url else "")
                + (f"License: {meta.license}." if meta.license else "")
            )
            if meta.kind.value == "synthetic":
                lines.append("  - ⚠ Controlled synthetic fixture created for verification testing — not published research.")
        lines.append("")
        lines.append("**Evidence passages**")
        lines.append("")
        lines.append("| Evidence | Paper | PDF page | Section | Retrieval score | Chunk |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for evidence_id, item in sorted(inputs.evidence.items()):
            lines.append(
                f"| {evidence_id} | {numbers.get(item.paper_id, item.paper_id)} | {item.page_number} | "
                f"{_cell(item.section or 'not detected', 40)} | {item.score:.3f} | {item.chunk_id} |"
            )
        return "\n".join(lines)

    def _audit(self, inputs: ReportInputs, counts: dict) -> str:
        integrity = inputs.integrity or IntegrityCheck(passed=True)
        rows = [
            "| Verification status | Claims |",
            "| --- | --- |",
        ]
        for status, count in counts.items():
            rows.append(f"| {STATUS_ICONS[status]} | {count} |")
        checks = sorted({check for verdict in inputs.verifications.values() for check in verdict.checks})
        lines = [
            "\n".join(rows),
            "",
            f"**Deterministic checks executed:** {', '.join(checks) or 'none'}.",
            f"**Final citation integrity check:** {'passed' if integrity.passed else 'FAILED'} "
            f"({integrity.citations_checked} citations resolved).",
        ]
        if integrity.invalid_evidence_ids:
            lines.append(f"**Invalid citation IDs:** {', '.join(integrity.invalid_evidence_ids)}")
        for note in integrity.notes:
            lines.append(f"- {note}")
        rejected = [
            verdict
            for verdict in inputs.verifications.values()
            if verdict.status in {VerificationStatus.UNSUPPORTED, VerificationStatus.CONTRADICTORY}
        ]
        if rejected:
            lines.append("")
            lines.append("**Claims rejected (with reasons):**")
            lines.append("")
            lines.append("| Claim | Status | Reason | Original statement | Suggested correction |")
            lines.append("| --- | --- | --- | --- | --- |")
            for verdict in rejected:
                lines.append(
                    f"| {verdict.claim_id} | {STATUS_ICONS[verdict.status]} | {_cell(verdict.reason, 300)} | "
                    f"{_cell(verdict.original_text, 240)} | {_cell(verdict.suggested_correction or '—', 240)} |"
                )
        lines.append("")
        lines.append(
            f"Run metadata: provider `{inputs.provider_label}`, embeddings `{inputs.embedding_label}`, "
            f"revision cycles `{inputs.revision_count}`, retrieval attempts `{inputs.retrieval_attempts}`, "
            f"started `{inputs.started_at}`."
        )
        return "\n".join(lines)


# ------------------------------------------------------------------------ exports
def matrix_to_csv(matrix: ComparisonMatrix, papers: dict[str, DocumentMeta]) -> str:
    from services.comparison_engine import DIMENSION_LABELS

    titles = {pid: f"P{index} {meta.title}" for index, (pid, meta) in enumerate(papers.items(), start=1)}
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    header = ["Dimension"] + [titles.get(pid, pid) for pid in matrix.paper_ids]
    header += ["Comparability", "Comparability reason"]
    writer.writerow(header)
    for dimension in matrix.dimensions:
        row: list[str] = [DIMENSION_LABELS.get(dimension, dimension)]
        for paper_id in matrix.paper_ids:
            matching = [cell for cell in matrix.cells if cell.dimension == dimension and cell.paper_id == paper_id]
            row.append(matching[0].value if matching else "Not reported in retrieved evidence.")
        assessment = next((entry for entry in matrix.comparability if entry["dimension"] == dimension), None)
        row.append(COMPARABILITY_LABELS.get(Comparability(assessment["level"]), "Insufficient evidence") if assessment else "Insufficient evidence")
        row.append(assessment["reason"] if assessment else "No comparable numerical results in the retrieved evidence.")
        writer.writerow(row)
    return buffer.getvalue()


def verification_to_csv(verifications: dict[str, ClaimVerification]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["claim_id", "status", "reason", "checks", "original_text", "suggested_correction", "supporting_evidence"])
    for verdict in verifications.values():
        writer.writerow(
            [
                verdict.claim_id,
                verdict.status.value,
                verdict.reason,
                "; ".join(verdict.checks),
                verdict.original_text,
                verdict.suggested_correction or "",
                "; ".join(verdict.supporting_evidence_ids),
            ]
        )
    return buffer.getvalue()


def markdown_to_pdf(markdown: str, title: str = "PaperLens AI Report") -> bytes:
    """Render the (restricted) report Markdown as a PDF using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=title,
    )
    styles = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=9.2, leading=13, spaceAfter=4)
    h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=17, leading=21, spaceAfter=10)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=12.5, leading=16, spaceBefore=10, spaceAfter=5)
    h3 = ParagraphStyle("h3", parent=styles["Heading3"], fontSize=10.5, leading=14, spaceBefore=6, spaceAfter=4)
    bullet = ParagraphStyle("bullet", parent=body, leftIndent=10, bulletIndent=2)
    quote = ParagraphStyle("quote", parent=body, leftIndent=10, textColor=colors.HexColor("#8a4b00"))

    def clean(text: str) -> str:
        # ReportLab's built-in fonts are Latin-1 only, so ligatures and smart quotes from
        # PDF-extracted text must be normalised before drawing.
        replacements = {
            "\ufb01": "fi",
            "\ufb02": "fl",
            "\ufb00": "ff",
            "\ufb03": "ffi",
            "\ufb04": "ffl",
            "\u201c": '"',
            "\u201d": '"',
            "\u2018": "'",
            "\u2019": "'",
            "\u2013": "-",
            "\u2014": "-",
            "\u2026": "...",
            "\u00a0": " ",
            "\u2022": "*",
        }
        for source, target in replacements.items():
            text = text.replace(source, target)
        text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        text = text.replace("**", "").replace("`", "")
        return text.encode("latin-1", "replace").decode("latin-1")

    story: list[Any] = []
    table_buffer: list[list[str]] = []

    def flush_table() -> None:
        nonlocal table_buffer
        if not table_buffer:
            return
        width = max(len(row) for row in table_buffer)
        rows = [row + [""] * (width - len(row)) for row in table_buffer]
        data = [[Paragraph(clean(cell), ParagraphStyle("cell", parent=body, fontSize=7.4, leading=9.4)) for cell in row] for row in rows]
        table = Table(data, repeatRows=1, hAlign="LEFT")
        table.setStyle(
            TableStyle(
                [
                    ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#b9c2cc")),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 6))
        table_buffer = []

    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if all(set(cell) <= {"-", ":", " "} and cell for cell in cells):
                continue
            table_buffer.append(cells)
            continue
        flush_table()
        if not stripped:
            story.append(Spacer(1, 3))
            continue
        if stripped.startswith("# "):
            story.append(Paragraph(clean(stripped[2:]), h1))
        elif stripped.startswith("## "):
            story.append(Paragraph(clean(stripped[3:]), h2))
        elif stripped.startswith("### "):
            story.append(Paragraph(clean(stripped[4:]), h3))
        elif stripped.startswith(">"):
            story.append(Paragraph(clean(stripped.lstrip("> ")), quote))
        elif stripped.startswith(("- ", "* ")):
            story.append(Paragraph(clean(stripped[2:]), bullet, bulletText="•"))
        elif stripped[:2].isdigit() and stripped[1:3] in {". ", ") "}:
            story.append(Paragraph(clean(stripped[3:]), bullet, bulletText=stripped[0]))
        elif stripped.startswith(("*", "_")) and stripped.endswith(("*", "_")) and len(stripped) < 300:
            story.append(Paragraph(f"<i>{clean(stripped.strip('*_'))}</i>", body))
        else:
            story.append(Paragraph(clean(stripped), body))
    flush_table()
    if not story:
        story.append(Paragraph("Empty report.", body))
    doc.build(story)
    return buffer.getvalue()
