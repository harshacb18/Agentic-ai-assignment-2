"""Retrieval: per-paper balance, metadata and coverage checks."""

from __future__ import annotations

from rag.retriever import DEFAULT_DIMENSIONS, Retriever
from schemas.models import PaperKind


def _retriever(manager, settings) -> Retriever:
    return Retriever(manager.store, settings)


def test_retrieves_from_every_selected_paper(manager, settings, fixtures):
    retriever = _retriever(manager, settings)
    papers = manager.lookup([fixtures["A"], fixtures["B"]])
    result = retriever.retrieve(
        "Compare the reported accuracy and datasets",
        paper_ids=list(papers.keys()),
        papers=papers,
        dimensions=["dataset", "reported_results", "methodology"],
        run_tag="test",
    )
    assert result.evidence
    assert set(result.per_paper_counts) == set(papers)
    assert all(count > 0 for count in result.per_paper_counts.values())
    assert not result.missing_papers
    assert result.sufficient


def test_evidence_keeps_full_citation_metadata(manager, settings, fixtures):
    retriever = _retriever(manager, settings)
    papers = manager.lookup([fixtures["A"]])
    result = retriever.retrieve(
        "accuracy results",
        paper_ids=list(papers.keys()),
        papers=papers,
        dimensions=["reported_results"],
        run_tag="meta",
    )
    evidence = result.evidence[0]
    assert evidence.evidence_id.startswith("EV-meta-")
    assert evidence.evidence_id in result.evidence_map
    assert evidence.paper_id in papers
    assert evidence.paper_title
    assert evidence.filename
    assert evidence.page_number >= 1
    assert evidence.chunk_id
    assert evidence.passage
    assert evidence.score is not None
    assert evidence.kind == PaperKind.SYNTHETIC
    assert "p." in evidence.page_ref


def test_evidence_ids_are_unique(manager, settings, fixtures):
    retriever = _retriever(manager, settings)
    papers = manager.lookup(list(fixtures.values()))
    result = retriever.retrieve("intrusion detection datasets", list(papers), papers, run_tag="uniq")
    ids = [item.evidence_id for item in result.evidence]
    assert len(ids) == len(set(ids))


def test_missing_paper_is_reported(manager, settings, fixtures):
    retriever = _retriever(manager, settings)
    papers = manager.lookup([fixtures["A"]])
    result = retriever.retrieve("accuracy", [fixtures["A"], "paper-does-not-exist"], papers, run_tag="miss")
    assert "paper-does-not-exist" in result.missing_papers
    assert not result.sufficient
    assert result.warnings


def test_threshold_filters_everything_when_impossible(manager, settings, fixtures):
    retriever = _retriever(manager, settings)
    papers = manager.lookup([fixtures["A"]])
    result = retriever.retrieve("accuracy", list(papers), papers, threshold=0.999, run_tag="thr")
    assert result.evidence == []
    assert result.warnings


def test_default_dimensions_cover_required_comparison_axes():
    for dimension in ("objective", "methodology", "dataset", "experimental_setup", "evaluation_metrics", "reported_results"):
        assert dimension in DEFAULT_DIMENSIONS


def test_query_expansion_per_dimension(manager, settings):
    retriever = _retriever(manager, settings)
    queries = retriever.build_queries("compare accuracy", ["dataset", "reported_results"])
    assert queries[0] == "compare accuracy"
    assert len(queries) >= 3
    assert len(set(queries)) == len(queries)
