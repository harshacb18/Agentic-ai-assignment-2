"""Multi-query, per-paper evidence retrieval with coverage checking."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from config.settings import Settings, get_settings
from rag.vector_store import VectorStore
from schemas.models import DocumentMeta, Evidence, PaperKind

#: Canonical research dimensions used across the comparison engine and prompts.
RESEARCH_DIMENSIONS: dict[str, str] = {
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

DIMENSION_QUERY_HINTS: dict[str, str] = {
    "objective": "research objective problem statement aim contribution",
    "methodology": "proposed methodology approach framework algorithm model",
    "algorithms": "algorithm classifier neural network architecture",
    "dataset": "dataset data collection benchmark corpus",
    "dataset_size": "dataset size number of samples records flows instances",
    "experimental_setup": "experimental setup training testing split environment hyperparameters",
    "evaluation_protocol": "evaluation protocol train test split cross-validation binary multiclass",
    "evaluation_metrics": "evaluation metrics accuracy precision recall f1 score false positive",
    "reported_results": "reported results accuracy detection rate performance table",
    "computational_requirements": "computational complexity training time runtime hardware memory",
    "strengths": "advantages strengths effective benefits",
    "limitations": "limitations drawbacks weaknesses threats to validity",
    "research_gap": "future work open challenges research gaps not addressed",
}

DEFAULT_DIMENSIONS: tuple[str, ...] = (
    "objective",
    "methodology",
    "algorithms",
    "dataset",
    "experimental_setup",
    "evaluation_metrics",
    "reported_results",
    "limitations",
    "research_gap",
)


@dataclass
class RetrievalResult:
    evidence: list[Evidence] = field(default_factory=list)
    per_paper_counts: dict[str, int] = field(default_factory=dict)
    missing_papers: list[str] = field(default_factory=list)
    missing_dimensions: dict[str, list[str]] = field(default_factory=dict)
    queries: list[str] = field(default_factory=list)
    sufficient: bool = True
    warnings: list[str] = field(default_factory=list)

    @property
    def evidence_map(self) -> dict[str, Evidence]:
        return {item.evidence_id: item for item in self.evidence}


class Retriever:
    """Balanced retrieval: every selected paper contributes evidence to the result."""

    def __init__(self, store: VectorStore, settings: Settings | None = None) -> None:
        self.store = store
        self.settings = settings or get_settings()

    # ------------------------------------------------------------------ queries
    def build_queries(self, query: str, dimensions: list[str], extra_requests: list[str] | None = None) -> list[str]:
        queries: list[str] = []
        if query.strip():
            queries.append(query.strip())
        for dimension in dimensions:
            hint = DIMENSION_QUERY_HINTS.get(dimension, dimension.replace("_", " "))
            queries.append(f"{hint} {query}".strip())
        for request in extra_requests or []:
            if request.strip():
                queries.append(request.strip())
        seen: list[str] = []
        for item in queries:
            if item and item not in seen:
                seen.append(item)
        return seen[:15]

    # --------------------------------------------------------------- retrieval
    def retrieve(
        self,
        query: str,
        paper_ids: list[str],
        papers: dict[str, DocumentMeta],
        dimensions: list[str] | None = None,
        queries: list[str] | None = None,
        run_tag: str = "run",
        top_k: int | None = None,
        per_paper_k: int | None = None,
        threshold: float | None = None,
    ) -> RetrievalResult:
        dimensions = dimensions or list(DEFAULT_DIMENSIONS)
        top_k = top_k or self.settings.top_k
        per_paper_k = per_paper_k or self.settings.per_paper_k
        threshold = self.settings.relevance_threshold if threshold is None else threshold
        queries = queries or self.build_queries(query, dimensions)

        result = RetrievalResult(queries=queries)
        evidence_items: list[Evidence] = []
        counter = 0

        for paper_id in paper_ids:
            meta = papers.get(paper_id)
            hits: dict[str, dict[str, Any]] = {}
            dimension_hits: dict[str, list[str]] = {dimension: [] for dimension in dimensions}
            for dimension in dimensions:
                dimension_query = f"{DIMENSION_QUERY_HINTS.get(dimension, dimension)} {query}".strip()
                per_dimension = max(1, min(top_k, per_paper_k))
                for hit in self.store.query(dimension_query, [paper_id], per_dimension, threshold):
                    chunk_id = hit["chunk_id"]
                    existing = hits.get(chunk_id)
                    if existing is None:
                        hits[chunk_id] = hit
                        existing = hit
                    elif hit["score"] > existing["score"]:
                        hits[chunk_id] = hit
                        existing = hit
                    if chunk_id not in dimension_hits[dimension]:
                        dimension_hits[dimension].append(chunk_id)

            # Deduplicate by chunk id and pick a balanced set per dimension first,
            # then by score, so one verbose paper cannot dominate.
            selected: list[str] = []
            for dimension in dimensions:
                for chunk_id in sorted(dimension_hits[dimension], key=lambda cid: (-hits[cid]["score"], cid))[:2]:
                    if chunk_id not in selected:
                        selected.append(chunk_id)
            remaining = sorted(
                (cid for cid in hits if cid not in selected), key=lambda cid: (-hits[cid]["score"], cid)
            )
            budget = max(per_paper_k, len(selected))
            for chunk_id in remaining:
                if len(selected) >= budget + 2:
                    break
                selected.append(chunk_id)

            for paper_index, chunk_id in enumerate(selected, start=1):
                hit = hits[chunk_id]
                counter += 1
                passage = hit["text"]
                evidence_items.append(
                    Evidence(
                        evidence_id=f"EV-{run_tag}-{counter:03d}",
                        paper_id=hit["paper_id"],
                        paper_title=hit.get("paper_title") or (meta.title if meta else "Unknown paper"),
                        filename=hit.get("filename") or (meta.filename if meta else ""),
                        authors=list(meta.authors) if meta else [],
                        year=hit.get("year") or (meta.year if meta else None),
                        page_number=int(hit.get("page_number") or 1),
                        printed_page_label=hit.get("printed_page_label"),
                        section=hit.get("section"),
                        chunk_id=hit["chunk_id"],
                        passage=passage,
                        score=round(float(hit["score"]), 4),
                        retrieval_query=DIMENSION_QUERY_HINTS.get(dimensions[0], query),
                        kind=PaperKind(hit.get("kind", PaperKind.USER.value)),
                    )
                )

            result.per_paper_counts[paper_id] = len(selected)
            if not selected:
                result.missing_papers.append(paper_id)

        # Coverage check per dimension per paper.
        for paper_id in paper_ids:
            paper_evidence = [item for item in evidence_items if item.paper_id == paper_id]
            missing: list[str] = []
            for dimension in dimensions:
                hint_terms = set(DIMENSION_QUERY_HINTS.get(dimension, "").split())
                covered = any(
                    (item.section or "").lower() in dimension.lower()
                    or len(hint_terms & set(item.passage.lower().split())) >= 3
                    for item in paper_evidence
                )
                if not covered:
                    missing.append(dimension)
            if missing:
                result.missing_dimensions[paper_id] = missing

        result.evidence = evidence_items
        result.sufficient = bool(evidence_items) and not result.missing_papers
        if result.missing_papers:
            result.warnings.append(
                "No indexed evidence matched for: "
                + ", ".join(papers[p].title if p in papers else p for p in result.missing_papers)
            )
        if not evidence_items:
            result.warnings.append(
                "No passages passed the relevance threshold. The question may be outside the indexed evidence."
            )
        return result

    def coverage_report(self, result: RetrievalResult, papers: dict[str, DocumentMeta]) -> str:
        lines = [f"{len(result.evidence)} evidence passages retrieved across {len(papers)} paper(s)."]
        for paper_id, count in result.per_paper_counts.items():
            title = papers[paper_id].title if paper_id in papers else paper_id
            lines.append(f"- {title}: {count} passages")
        if result.missing_papers:
            lines.append("Papers without evidence: " + ", ".join(result.missing_papers))
        return "\n".join(lines)
