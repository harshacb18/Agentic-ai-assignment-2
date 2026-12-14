"""Deterministic citation and numerical validation."""

from __future__ import annotations

from schemas.models import Claim, ClaimKind, Evidence, NumericalResult
from services.citation_validator import CitationValidator


def evidence(
    evidence_id: str = "EV-1",
    value_text: str = "On the CIC-IDS2017 dataset the model reaches an accuracy of 91.2 percent.",
) -> Evidence:
    return Evidence(
        evidence_id=evidence_id,
        paper_id="paper-a",
        paper_title="Synthetic Study C",
        filename="c.md",
        page_number=5,
        section="Results",
        chunk_id="paper-a-p5-c0",
        passage=value_text,
        score=0.8,
    )


def make_claim(**overrides) -> Claim:
    payload = {
        "claim_id": "CLM-1",
        "text": "Synthetic Study C reports accuracy 91.2% on CIC-IDS2017.",
        "dimension": "reported_results",
        "evidence_ids": ["EV-1"],
        "paper_ids": ["paper-a"],
        "numerical_results": [
            NumericalResult(metric="accuracy", value=91.2, unit="%", dataset="CIC-IDS2017", evidence_ids=["EV-1"])
        ],
    }
    payload.update(overrides)
    return Claim(**payload)


def test_valid_claim_passes():
    validator = CitationValidator({"EV-1": evidence()})
    check = validator.check_claim(make_claim())
    assert check.passed
    assert check.citation_ok
    assert check.numeric_ok
    assert check.support_ratio > 0


def test_unknown_evidence_id_is_rejected():
    validator = CitationValidator({"EV-1": evidence()})
    check = validator.check_claim(make_claim(evidence_ids=["EV-INVALID"]))
    assert not check.passed
    assert "EV-INVALID" in check.missing_evidence_ids


def test_claim_without_citation_is_rejected():
    validator = CitationValidator({"EV-1": evidence()})
    check = validator.check_claim(make_claim(evidence_ids=[], numerical_results=[]))
    assert not check.citation_ok


def test_number_missing_from_passage_is_detected():
    validator = CitationValidator({"EV-1": evidence(value_text="The model reaches high accuracy on several datasets.")})
    check = validator.check_claim(make_claim())
    assert not check.numeric_ok
    assert any("does not appear" in issue for issue in check.number_issues)


def test_dataset_not_mentioned_in_passage_is_detected():
    validator = CitationValidator({"EV-1": evidence(value_text="The model reaches an accuracy of 91.2 percent.")})
    claim = make_claim(
        numerical_results=[
            NumericalResult(metric="accuracy", value=91.2, unit="%", dataset="TON-IoT", evidence_ids=["EV-1"])
        ]
    )
    check = validator.check_claim(claim)
    assert not check.numeric_ok
    assert any("dataset" in issue.lower() for issue in check.number_issues)


def test_page_reference_mismatch_is_detected():
    validator = CitationValidator({"EV-1": evidence()})
    claim = make_claim(text="As shown on PDF p. 9, the model reports accuracy 91.2%.")
    check = validator.check_claim(claim)
    assert not check.page_ok


def test_report_integrity_flags_invalid_citations():
    validator = CitationValidator({"EV-1": evidence()})
    result = validator.validate_report("Findings [P1, PDF p. 5, Results, EV-404] and [EV-1].")
    assert not result.passed
    assert "EV-404" in result.invalid_evidence_ids


def test_report_integrity_flags_unverified_claim_ids():
    validator = CitationValidator({"EV-1": evidence()})
    result = validator.validate_report("Claim (CLM-999) supported by [EV-1].", verified_claim_ids={"CLM-1"})
    assert not result.passed
    assert "CLM-999" in result.unverified_claims


def test_report_without_citations_fails():
    validator = CitationValidator({"EV-1": evidence()})
    result = validator.validate_report("A report with no citations at all.")
    assert not result.passed


def test_interpretation_claims_do_not_require_numbers_in_passage():
    validator = CitationValidator({"EV-1": evidence()})
    claim = Claim(
        claim_id="CLM-INT",
        text="Interpretation: the reported values are not directly comparable.",
        dimension="reported_results",
        kind=ClaimKind.INTERPRETATION,
        evidence_ids=["EV-1"],
        paper_ids=["paper-a"],
    )
    check = validator.check_claim(claim)
    assert check.passed
