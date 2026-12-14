"""Report structure, exports and provisional labelling."""

from __future__ import annotations

import csv
import io

from schemas.models import (
    Claim,
    ClaimKind,
    ClaimVerification,
    Comparability,
    ComparisonCell,
    ComparisonMatrix,
    DocumentMeta,
    Evidence,
    HumanReviewRequest,
    NumericalResult,
    VerificationStatus,
)
from services.report_generator import (
    ReportGenerator,
    ReportInputs,
    markdown_to_pdf,
    matrix_to_csv,
    verification_to_csv,
)

REQUIRED_HEADINGS = [
    "Executive summary",
    "Research question",
    "Selected research papers",
    "Comparison methodology",
    "Research comparison matrix",
    "Published findings",
    "Interpretation and analysis",
    "Methodological differences",
    "Reported experimental results",
    "Comparability assessment",
    "Contradictory or unsupported findings",
    "Research gaps",
    "Limitations",
    "Human review status",
    "Conclusion",
    "References and citations",
    "Verification audit summary",
]


def _evidence() -> Evidence:
    return Evidence(
        evidence_id="EV-1",
        paper_id="p1",
        paper_title="Paper one",
        filename="one.md",
        page_number=4,
        section="Results",
        chunk_id="p1-p4-c0",
        passage="Paper one reports an accuracy of 98.0 percent on CIC-IDS2017.",
        score=0.77,
    )


def _inputs(provisional: bool = False) -> ReportInputs:
    paper = DocumentMeta(paper_id="p1", title="Paper one", filename="one.md", sha256="abc", page_count=10, chunk_count=12)
    claim = Claim(
        claim_id="CLM-1",
        text="Paper one reports accuracy 98.0% on CIC-IDS2017.",
        dimension="reported_results",
        evidence_ids=["EV-1"],
        paper_ids=["p1"],
        numerical_results=[
            NumericalResult(metric="accuracy", value=98.0, unit="%", dataset="CIC-IDS2017", evidence_ids=["EV-1"])
        ],
    )
    verification = ClaimVerification(
        claim_id="CLM-1",
        status=VerificationStatus.VERIFIED,
        reason="Citations resolve and the value appears in the passage.",
        supporting_evidence_ids=["EV-1"],
        checks=["citation_resolution"],
        original_text=claim.text,
    )
    matrix = ComparisonMatrix(
        dimensions=["reported_results"],
        paper_ids=["p1"],
        cells=[
            ComparisonCell(
                dimension="reported_results",
                paper_id="p1",
                value=claim.text,
                evidence_ids=["EV-1"],
                comparability=Comparability.DIRECTLY_COMPARABLE,
            )
        ],
        comparability=[{"dimension": "reported_results", "level": "directly_comparable", "reason": "same dataset"}],
    )
    review = HumanReviewRequest(
        review_id="HR-1",
        run_id="run-1",
        claim_id="CLM-2",
        claim_text="Unsupported statement",
        reason="No passage supports this claim.",
    )
    return ReportInputs(
        run_id="run-1",
        query="Compare detection methods and accuracy",
        papers={"p1": paper},
        claims=[claim],
        verifications={"CLM-1": verification},
        matrix=matrix,
        evidence={"EV-1": _evidence()},
        reviews=[review] if provisional else [],
        provisional=provisional,
        provider_label="deterministic offline engine",
        embedding_label="hashing",
    )


def test_report_contains_all_required_sections():
    artifact = ReportGenerator().build(_inputs())
    for heading in REQUIRED_HEADINGS:
        assert heading in artifact.markdown, heading
    assert "EV-1" in artifact.markdown
    assert "CLM-1" in artifact.markdown
    assert artifact.citations_checked == 0  # integrity check runs separately


def test_provisional_report_is_labelled():
    artifact = ReportGenerator().build(_inputs(provisional=True))
    assert artifact.provisional
    assert "PROVISIONAL REPORT" in artifact.markdown
    assert "HR-1" in artifact.markdown


def test_final_report_is_not_labelled_provisional():
    artifact = ReportGenerator().build(_inputs(provisional=False))
    assert not artifact.provisional
    assert "PROVISIONAL REPORT" not in artifact.markdown


def test_pdf_export_produces_valid_pdf():
    artifact = ReportGenerator().build(_inputs())
    pdf = markdown_to_pdf(artifact.markdown, artifact.title)
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 3000


def test_csv_exports_are_parseable():
    inputs = _inputs()
    matrix_csv = matrix_to_csv(inputs.matrix, inputs.papers)
    rows = list(csv.reader(io.StringIO(matrix_csv)))
    assert rows[0][0] == "Dimension"
    assert any("Reported results" in row[0] for row in rows)

    audit_csv = verification_to_csv(inputs.verifications)
    audit_rows = list(csv.reader(io.StringIO(audit_csv)))
    assert audit_rows[0][0] == "claim_id"
    assert audit_rows[1][1] == "VERIFIED"
