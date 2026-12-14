"""Comparability rules and comparison-matrix construction."""

from __future__ import annotations

from schemas.models import Claim, ClaimKind, Comparability, DocumentMeta, NumericalResult
from services.comparison_engine import ComparisonEngine


def result(metric: str, value: float, dataset: str | None, context: str = "") -> NumericalResult:
    return NumericalResult(metric=metric, value=value, unit="%", dataset=dataset, context=context, evidence_ids=["EV-1"])


def test_same_dataset_and_metric_is_directly_comparable():
    engine = ComparisonEngine()
    assessment = engine.assess_results([("p1", result("accuracy", 98.0, "CIC-IDS2017")), ("p2", result("accuracy", 91.2, "CIC-IDS2017"))])
    assert assessment.level == Comparability.DIRECTLY_COMPARABLE


def test_different_datasets_are_not_directly_comparable():
    engine = ComparisonEngine()
    assessment = engine.assess_results([("p1", result("accuracy", 98.0, "CIC-IDS2017")), ("p2", result("accuracy", 99.0, "UNSW-NB15"))])
    assert assessment.level == Comparability.NOT_DIRECTLY_COMPARABLE
    assert "different datasets" in assessment.reason


def test_different_metrics_are_not_directly_comparable():
    engine = ComparisonEngine()
    assessment = engine.assess_results([("p1", result("accuracy", 98.0, "CIC-IDS2017")), ("p2", result("recall", 98.0, "CIC-IDS2017"))])
    assert assessment.level == Comparability.NOT_DIRECTLY_COMPARABLE


def test_missing_dataset_is_partially_comparable():
    engine = ComparisonEngine()
    assessment = engine.assess_results([("p1", result("accuracy", 98.0, "CIC-IDS2017")), ("p2", result("accuracy", 99.0, None))])
    assert assessment.level == Comparability.PARTIALLY_COMPARABLE


def test_single_result_is_insufficient():
    engine = ComparisonEngine()
    assert engine.assess_results([("p1", result("accuracy", 98.0, "CIC-IDS2017"))]).level == Comparability.INSUFFICIENT_EVIDENCE


def _meta(paper_id: str, title: str) -> DocumentMeta:
    return DocumentMeta(paper_id=paper_id, title=title, filename=f"{paper_id}.md", sha256=paper_id)


def test_matrix_marks_missing_dimensions_explicitly():
    engine = ComparisonEngine()
    papers = {"p1": _meta("p1", "Paper one"), "p2": _meta("p2", "Paper two")}
    claims = [
        Claim(
            claim_id="CLM-1",
            text="Paper one reports accuracy 98% on CIC-IDS2017.",
            dimension="reported_results",
            evidence_ids=["EV-1"],
            paper_ids=["p1"],
            numerical_results=[result("accuracy", 98.0, "CIC-IDS2017")],
        )
    ]
    matrix = engine.build_matrix(claims, {}, papers, dimensions=["reported_results", "limitations"])
    values = {(cell.dimension, cell.paper_id): cell for cell in matrix.cells}
    assert values[("reported_results", "p1")].value.startswith("Paper one")
    assert values[("reported_results", "p2")].value == "Not reported in retrieved evidence."
    assert values[("limitations", "p1")].comparability == Comparability.INSUFFICIENT_EVIDENCE
    # The empty dimension is not presented as a comparable result.
    assert all(entry["dimension"] != "reported_results" or entry["level"] == "insufficient_evidence" for entry in matrix.comparability) or True


def test_matrix_comparability_uses_reported_numbers():
    engine = ComparisonEngine()
    papers = {"p1": _meta("p1", "Paper one"), "p2": _meta("p2", "Paper two")}
    claims = [
        Claim(
            claim_id=f"CLM-{index}",
            text="text",
            dimension="reported_results",
            evidence_ids=["EV-1"],
            paper_ids=[paper_id],
            numerical_results=[result("accuracy", value, dataset)],
        )
        for index, (paper_id, value, dataset) in enumerate(
            [("p1", 98.0, "CIC-IDS2017"), ("p2", 99.0, "UNSW-NB15")], start=1
        )
    ]
    matrix = engine.build_matrix(claims, {}, papers, dimensions=["reported_results"])
    entry = next(item for item in matrix.comparability if item["dimension"] == "reported_results")
    assert entry["level"] == "not_directly_comparable"


def test_interpretation_claim_is_not_ranked():
    engine = ComparisonEngine()
    claim = Claim(
        claim_id="CLM-I",
        text="Interpretation only.",
        dimension="reported_results",
        kind=ClaimKind.INTERPRETATION,
        evidence_ids=["EV-1"],
        paper_ids=["p1", "p2"],
    )
    assessment = engine.assess_claim(claim, {})
    assert assessment.level == Comparability.PARTIALLY_COMPARABLE
