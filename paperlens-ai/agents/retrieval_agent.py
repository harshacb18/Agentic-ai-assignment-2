"""Agent 1 — Retrieval Agent.

Plans focused queries, retrieves evidence separately from each selected paper, ranks
and deduplicates it, preserves citation metadata and reports when evidence is missing.
"""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, append_log
from rag.retriever import DEFAULT_DIMENSIONS, RESEARCH_DIMENSIONS, Retriever
from schemas.models import DocumentMeta, Evidence, PaperKind, QueryPlan
from services.evidence_extraction import METRIC_PATTERNS, detect_datasets
from services.prompts import load_prompt
from workflows.state import dump_evidence

FLAT_QUERY_DIMENSIONS = (
    "objective",
    "methodology",
    "dataset",
    "experimental_setup",
    "evaluation_metrics",
    "reported_results",
    "limitations",
)


class RetrievalAgent(BaseAgent):
    name = "Retrieval Agent"
    description = "Plans queries and retrieves evidence-grounded passages from each selected paper."

    def _plan_queries(self, query: str, dimensions: list[str], extra: list[str]) -> tuple[list[str], str]:
        fallback = self.context.retriever.build_queries(query, dimensions, extra)
        if self.context.provider.name == "mock":
            plan = QueryPlan(queries=fallback, dimensions=dimensions)
            return plan.queries, "deterministic query planner (offline engine)"
        system = load_prompt("retrieval_agent")
        user = (
            f"Research question: {query}\n"
            f"Research dimensions: {', '.join(dimensions)}\n"
            f"Additional evidence requests: {', '.join(extra) or 'none'}\n"
            "Return JSON: {\"queries\": [..], \"dimensions\": [..]}"
        )
        try:
            plan = self.context.provider.complete_json(
                "query_plan", QueryPlan, {"query": query, "dimensions": dimensions}, system=system, user=user
            )
            queries = [q for q in plan.queries if q.strip()][:12] or fallback
            return queries, f"LLM query planner ({self.context.provider.model})"
        except Exception as exc:  # graceful degradation
            return fallback, f"deterministic query planner (LLM planning failed: {exc})"

    @staticmethod
    def _query_entity_gaps(query: str, evidence: list[Evidence]) -> tuple[list[str], list[str]]:
        """Detect dataset/metric entities named in the question but absent from the evidence.

        This is what prevents the workflow from answering a question about TON-IoT with
        results obtained on CIC-IDS2017 purely because the vectors are nearby.
        """
        corpus = " ".join(item.passage for item in evidence).lower()
        missing_datasets = [name for name in detect_datasets(query) if name.lower() not in corpus]
        missing_metrics: list[str] = []
        for name, pattern in METRIC_PATTERNS:
            if not pattern.search(query):
                continue
            if not any(pattern.search(item.passage) for item in evidence):
                missing_metrics.append(name)
        return missing_datasets, missing_metrics

    def run(self, state: dict[str, Any]) -> dict[str, Any]:
        started = self.timer()
        query = state.get("user_query", "")
        paper_ids = list(state.get("selected_paper_ids", []))
        dimensions = list(state.get("research_dimensions") or DEFAULT_DIMENSIONS)
        extra = list(state.get("retrieval_requests", []))
        attempt = int(state.get("retrieval_attempt_count", 0)) + 1
        papers: dict[str, DocumentMeta] = self.context.papers

        queries, planner_note = self._plan_queries(query, dimensions, extra)
        retrieval = self.context.retriever.retrieve(
            query=query,
            paper_ids=paper_ids,
            papers=papers,
            dimensions=dimensions,
            queries=queries,
            run_tag=self.context.run_tag,
            per_paper_k=self.context.settings.per_paper_k + (attempt - 1),
        )
        self.context.repo.save_evidence(self.context.run_id, retrieval.evidence)

        missing_titles = [
            papers[pid].title if pid in papers else pid for pid in retrieval.missing_papers
        ]
        missing_datasets, missing_metrics = self._query_entity_gaps(query, retrieval.evidence)
        insufficient = (
            (not retrieval.evidence)
            or bool(retrieval.missing_papers)
            or bool(missing_datasets)
            or bool(missing_metrics)
        )
        warnings = list(retrieval.warnings)
        if missing_datasets:
            warnings.append(
                "No retrieved passage mentions the dataset(s) named in the question: "
                + ", ".join(missing_datasets)
                + ". No result was invented for them."
            )
        if missing_metrics:
            warnings.append(
                "The retrieved passages do not report the requested metric(s): " + ", ".join(missing_metrics) + "."
            )
        if retrieval.missing_dimensions:
            gaps = {
                (papers[pid].title if pid in papers else pid): [RESEARCH_DIMENSIONS.get(d, d) for d in dims]
                for pid, dims in retrieval.missing_dimensions.items()
            }
            warnings.append(
                "Dimensions without retrieved evidence: "
                + "; ".join(f"{title}: {', '.join(dims)}" for title, dims in gaps.items())
            )

        sections = sorted({item.section for item in retrieval.evidence if item.section})
        output_summary = (
            f"{len(retrieval.evidence)} passages from {len(paper_ids) - len(retrieval.missing_papers)}/"
            f"{len(paper_ids)} papers (attempt {attempt}); sections: {', '.join(sections[:6]) or 'none detected'}"
        )
        if insufficient:
            output_summary += f"; INSUFFICIENT EVIDENCE for: {', '.join(missing_titles) or 'all papers'}"

        entry = self.log(
            status="warning" if insufficient else "success",
            input_summary=f"query='{query}' papers={len(paper_ids)} attempt={attempt} planner={planner_note}",
            output_summary=output_summary,
            duration_ms=self.elapsed_ms(started),
            evidence_ids=[item.evidence_id for item in retrieval.evidence],
            revision_count=int(state.get("revision_count", 0)),
            details={
                "queries": queries,
                "planner": planner_note,
                "per_paper_counts": retrieval.per_paper_counts,
                "missing_papers": retrieval.missing_papers,
                "warnings": warnings,
                "attempt": attempt,
                "synthetic_evidence": any(item.kind == PaperKind.SYNTHETIC for item in retrieval.evidence),
            },
        )
        return {
            "retrieval_queries": queries,
            "evidence": dump_evidence(retrieval.evidence),
            "evidence_summary": self.context.retriever.coverage_report(retrieval, papers),
            "insufficient_evidence": insufficient,
            "evidence_limitations": warnings,
            "retrieval_attempt_count": attempt,
            "retrieval_requests": [],
            "agent_logs": append_log(state.get("agent_logs"), entry),
            "errors": list(state.get("errors", [])) + ([] if retrieval.evidence else ["No evidence retrieved."]),
        }
