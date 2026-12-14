"""Comparability analysis and the structured comparison matrix."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from schemas.models import (
    Claim,
    ClaimKind,
    Comparability,
    ComparisonCell,
    ComparisonMatrix,
    DocumentMeta,
    Evidence,
    NumericalResult,
)
from services.evidence_extraction import detect_datasets

PROTOCOL_PATTERNS: dict[str, tuple[str, ...]] = {
    "binary classification": ("binary classification", "binary classification task", "normal vs attack"),
    "multi-class classification": ("multi-class", "multiclass", "multi class", "category classification"),
    "cross-validation": ("cross-validation", "cross validation", "k-fold"),
    "train/test split": ("train/test split", "training and testing", "hold-out", "holdout"),
    "unsupervised": ("unsupervised", "without supervision", "anomaly detection"),
}

DIMENSION_LABELS: dict[str, str] = {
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
}

MATRIX_DIMENSIONS: tuple[str, ...] = (
    "objective",
    "methodology",
    "algorithms",
    "dataset",
    "dataset_size",
    "experimental_setup",
    "evaluation_protocol",
    "evaluation_metrics",
    "reported_results",
    "computational_requirements",
    "strengths",
    "limitations",
    "research_gap",
)

NOT_REPORTED = "Not reported in retrieved evidence."


@dataclass
class ComparabilityAssessment:
    level: Comparability
    reason: str


def detect_protocols(text: str) -> list[str]:
    lower = text.lower()
    return [name for name, phrases in PROTOCOL_PATTERNS.items() if any(phrase in lower for phrase in phrases)]


class ComparisonEngine:
    """Decides whether two reported results may be compared, and why."""

    def assess_results(
        self,
        results: Iterable[tuple[str, NumericalResult]],
    ) -> ComparabilityAssessment:
        items = list(results)
        if len(items) < 2:
            return ComparabilityAssessment(
                Comparability.INSUFFICIENT_EVIDENCE,
                "Fewer than two reported results are available in the retrieved evidence.",
            )
        metrics = {result.metric.lower() for _, result in items}
        datasets = {(result.dataset or "").lower() for _, result in items}
        missing_dataset = any(not result.dataset for _, result in items)
        protocols = {tuple(sorted(detect_protocols(result.context or ""))) for _, result in items}

        if len(metrics) > 1:
            return ComparabilityAssessment(
                Comparability.NOT_DIRECTLY_COMPARABLE,
                "Different evaluation metrics are reported ("
                + ", ".join(sorted({result.metric for _, result in items}))
                + "), so the values measure different things.",
            )
        if missing_dataset:
            missing = [paper_id for paper_id, result in items if not result.dataset]
            return ComparabilityAssessment(
                Comparability.PARTIALLY_COMPARABLE,
                "The dataset is not stated in the retrieved evidence for: " + ", ".join(missing) + ".",
            )
        if len(datasets) > 1:
            return ComparabilityAssessment(
                Comparability.NOT_DIRECTLY_COMPARABLE,
                "Results were obtained on different datasets ("
                + ", ".join(sorted({result.dataset or 'unspecified' for _, result in items}))
                + "), so a higher value does not establish a better method.",
            )
        if len(protocols) > 1:
            return ComparabilityAssessment(
                Comparability.PARTIALLY_COMPARABLE,
                "The same dataset is used but the reported evaluation protocols differ, "
                "so values are only partially comparable.",
            )
        return ComparabilityAssessment(
            Comparability.DIRECTLY_COMPARABLE,
            "Same dataset, metric and reported protocol appear in the retrieved evidence.",
        )

    def assess_claim(self, claim: Claim, evidence: dict[str, Evidence]) -> ComparabilityAssessment:
        cited = [evidence[eid] for eid in claim.evidence_ids if eid in evidence]
        if claim.kind == ClaimKind.INTERPRETATION:
            return ComparabilityAssessment(Comparability.PARTIALLY_COMPARABLE, "Interpretive statement derived from cited findings.")
        if len(claim.paper_ids) >= 2 or len(cited) >= 2:
            if claim.numerical_results:
                return self.assess_results(
                    list(zip(claim.paper_ids + [""] * len(claim.numerical_results), claim.numerical_results))[: len(claim.numerical_results)]
                )
            datasets: list[str] = []
            for item in cited:
                datasets.extend(detect_datasets(item.passage))
            unique = sorted(set(datasets))
            if len(unique) > 1:
                return ComparabilityAssessment(
                    Comparability.NOT_DIRECTLY_COMPARABLE,
                    "The cited papers evaluate on different datasets (" + ", ".join(unique) + ").",
                )
            if not unique:
                return ComparabilityAssessment(
                    Comparability.INSUFFICIENT_EVIDENCE,
                    "The cited passages do not state a dataset, so comparability cannot be established.",
                )
            return ComparabilityAssessment(Comparability.PARTIALLY_COMPARABLE, "Shared dataset mentioned in the cited passages.")
        return ComparabilityAssessment(
            Comparability.DIRECTLY_COMPARABLE,
            "Single-paper statement with direct citations.",
        )

    def build_matrix(
        self,
        claims: list[Claim],
        evidence: dict[str, Evidence],
        papers: dict[str, DocumentMeta],
        dimensions: list[str] | None = None,
    ) -> ComparisonMatrix:
        dimensions = dimensions or list(MATRIX_DIMENSIONS)
        matrix = ComparisonMatrix(dimensions=dimensions, paper_ids=list(papers.keys()))
        for dimension in dimensions:
            dimension_claims = [claim for claim in claims if claim.dimension == dimension]
            # Comparability is assessed once per dimension using all reported numbers.
            numeric = [
                (claim.paper_ids[0] if claim.paper_ids else "", result)
                for claim in dimension_claims
                for result in claim.numerical_results
            ]
            assessment = self.assess_results(numeric) if len(numeric) >= 2 else None
            for paper_id, meta in papers.items():
                paper_claims = [claim for claim in dimension_claims if paper_id in claim.paper_ids]
                paper_claims.sort(key=lambda claim: (claim.kind != ClaimKind.PUBLISHED_FINDING, -len(claim.evidence_ids)))
                if paper_claims:
                    best = paper_claims[0]
                    value = best.text
                    evidence_ids = best.evidence_ids
                    level = best.comparability or (
                        assessment.level if assessment else Comparability.DIRECTLY_COMPARABLE
                    )
                    reason = best.comparability_reason or (assessment.reason if assessment else None)
                else:
                    value = NOT_REPORTED
                    evidence_ids = []
                    level = Comparability.INSUFFICIENT_EVIDENCE
                    reason = f"No retrieved passage for '{DIMENSION_LABELS.get(dimension, dimension)}' in {meta.title}."
                matrix.cells.append(
                    ComparisonCell(
                        dimension=dimension,
                        paper_id=paper_id,
                        value=value if len(value) <= 600 else value[:597] + "…",
                        evidence_ids=evidence_ids,
                        comparability=level,
                        comparability_reason=reason,
                    )
                )
            if assessment:
                matrix.comparability.append(
                    {
                        "dimension": dimension,
                        "level": assessment.level.value,
                        "reason": assessment.reason,
                        "paper_ids": [pid for pid, _ in numeric],
                    }
                )
        return matrix

    def matrix_rows(self, matrix: ComparisonMatrix, papers: dict[str, DocumentMeta]) -> list[dict[str, Any]]:
        """Flatten the matrix for CSV/DataFrame rendering (readable column names)."""
        rows: list[dict[str, Any]] = []
        for dimension in matrix.dimensions:
            row: dict[str, Any] = {"Dimension": DIMENSION_LABELS.get(dimension, dimension)}
            for cell in (c for c in matrix.cells if c.dimension == dimension):
                title = papers[cell.paper_id].title if cell.paper_id in papers else cell.paper_id
                short = title if len(title) <= 60 else title[:57] + "…"
                row[short] = cell.value
            rows.append(row)
        return rows

    def comparability_table(self, matrix: ComparisonMatrix) -> list[dict[str, str]]:
        return [
            {
                "Dimension": DIMENSION_LABELS.get(entry["dimension"], entry["dimension"]),
                "Comparability": entry["level"],
                "Reason": entry["reason"],
            }
            for entry in matrix.comparability
        ]
