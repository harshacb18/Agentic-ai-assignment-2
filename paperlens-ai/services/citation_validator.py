"""Deterministic citation and numerical integrity checks.

These checks never trust the LLM: they resolve every evidence ID against the
evidence actually retrieved for the run, confirm page references, and confirm that
each reported number literally appears in the cited passage.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from schemas.models import Claim, ClaimKind, Evidence, IntegrityCheck
from services.evidence_extraction import term_overlap, value_present

EVIDENCE_ID_RE = re.compile(r"\bEV-[A-Za-z0-9][A-Za-z0-9\-_]{1,40}")
CLAIM_ID_RE = re.compile(r"\bCLM-[A-Za-z0-9][A-Za-z0-9\-_]{1,40}")
PAGE_REF_RE = re.compile(r"\bPDF p{1,2}\.?\s*(\d{1,4})\b", re.I)
#: Sections 6–7 contain the verified findings; only these may cite claim IDs as findings.
FINDINGS_START = "## 6. Published findings"
FINDINGS_END = "## 8. Methodological differences"


@dataclass
class ClaimCheck:
    claim_id: str
    citation_ok: bool = True
    missing_evidence_ids: list[str] = field(default_factory=list)
    numeric_ok: bool = True
    number_issues: list[str] = field(default_factory=list)
    page_ok: bool = True
    page_issues: list[str] = field(default_factory=list)
    support_ratio: float = 0.0
    best_matching_evidence: str | None = None
    notes: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.citation_ok and self.numeric_ok and self.page_ok


class CitationValidator:
    def __init__(self, evidence: dict[str, Evidence]) -> None:
        self.evidence = evidence

    # ------------------------------------------------------------------ claims
    def check_claim(self, claim: Claim) -> ClaimCheck:
        result = ClaimCheck(claim_id=claim.claim_id)
        if not claim.evidence_ids:
            result.citation_ok = False
            result.notes.append("Claim has no evidence citation.")
        for evidence_id in claim.evidence_ids:
            if evidence_id not in self.evidence:
                result.citation_ok = False
                result.missing_evidence_ids.append(evidence_id)

        cited = [self.evidence[eid] for eid in claim.evidence_ids if eid in self.evidence]
        # Page references written in prose must match a cited passage.
        for page in {int(match) for match in PAGE_REF_RE.findall(claim.text)}:
            if cited and not any(item.page_number == page for item in cited):
                result.page_ok = False
                result.page_issues.append(
                    f"Claim mentions page {page} but no cited passage is from that page."
                )

        numeric_issues: list[str] = []
        for number in claim.numerical_results:
            if number.evidence_ids:
                for evidence_id in number.evidence_ids:
                    if evidence_id not in self.evidence:
                        numeric_issues.append(f"{number.display}: unknown evidence id {evidence_id}")
            supporting = [self.evidence[eid] for eid in (number.evidence_ids or claim.evidence_ids) if eid in self.evidence]
            if not supporting:
                numeric_issues.append(f"{number.display}: no resolvable supporting passage")
                continue
            if not any(value_present(item.passage, number.value) for item in supporting):
                numeric_issues.append(
                    f"{number.display}: the value does not appear in the cited passage"
                )
            if number.dataset and not any(
                number.dataset.split("-")[0].lower() in item.passage.lower() for item in supporting
            ):
                numeric_issues.append(
                    f"{number.display}: dataset '{number.dataset}' is not mentioned in the cited passage"
                )
        if numeric_issues:
            result.numeric_ok = False
            result.number_issues = numeric_issues

        if cited:
            # Multi-source claims are supported by the union of their cited passages.
            if len(cited) > 1:
                result.support_ratio = round(term_overlap(claim.text, " ".join(item.passage for item in cited)), 3)
            else:
                result.support_ratio = round(term_overlap(claim.text, cited[0].passage), 3)
            overlaps = [term_overlap(claim.text, item.passage) for item in cited]
            best_index = overlaps.index(max(overlaps))
            result.best_matching_evidence = cited[best_index].evidence_id
        return result

    def checks_for_prompt(self, claim: Claim) -> ClaimCheck:
        """Same as check_claim but tolerant of interpretation claims without numbers."""
        check = self.check_claim(claim)
        if claim.kind == ClaimKind.INTERPRETATION and not claim.numerical_results:
            check.numeric_ok = True
            check.number_issues = []
        return check

    # ------------------------------------------------------------------ report
    def validate_report(self, markdown: str, verified_claim_ids: set[str] | None = None) -> IntegrityCheck:
        check = IntegrityCheck(passed=True)
        referenced = set(EVIDENCE_ID_RE.findall(markdown or ""))
        check.citations_checked = len(referenced)
        for evidence_id in referenced:
            if evidence_id not in self.evidence:
                check.invalid_evidence_ids.append(evidence_id)
        if check.invalid_evidence_ids:
            check.passed = False
            check.notes.append(
                f"{len(check.invalid_evidence_ids)} citation(s) in the report do not resolve to retrieved evidence."
            )
        if not referenced:
            check.passed = False
            check.notes.append("The report contains no evidence citations.")
        if verified_claim_ids is not None:
            # Only the findings sections may present claim IDs; the audit sections may
            # legitimately reference rejected claims by ID.
            text = markdown or ""
            if FINDINGS_START in text and FINDINGS_END in text:
                text = text.split(FINDINGS_START, 1)[1].split(FINDINGS_END, 1)[0]
            cited_claims = set(CLAIM_ID_RE.findall(text))
            unknown = {cid for cid in cited_claims if cid not in verified_claim_ids}
            if unknown:
                check.unverified_claims = sorted(unknown)
                check.passed = False
                check.notes.append(f"{len(unknown)} claim id(s) presented as findings are not verified.")
        return check


def extract_citations(text: str) -> list[str]:
    return sorted(set(EVIDENCE_ID_RE.findall(text or "")))
