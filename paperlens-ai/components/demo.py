"""Reproducible demonstration scenarios (A–E) driven by the real workflow."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from config.settings import SYNTHETIC_DIR
from rag.document_manager import DocumentManager
from schemas.models import PaperKind
from workflows.research_graph import ResearchWorkflow

TITLE_RE = re.compile(r"Synthetic Study ([A-Z])")


@dataclass
class Scenario:
    key: str
    name: str
    intent: str
    query: str
    fixture_letters: list[str]
    fault_injections: list[str] = field(default_factory=list)
    expected: str = ""


SCENARIOS: dict[str, Scenario] = {
    "A": Scenario(
        key="A",
        name="Scenario A — Successful comparison",
        intent="Three papers, evidence from each, verified report.",
        query=(
            "Compare the detection methods, datasets and reported accuracy of the selected studies, "
            "and state whether their reported results are directly comparable."
        ),
        fixture_letters=["A", "B", "D"],
        expected="Evidence retrieved per paper, claims verified, report produced.",
    ),
    "B": Scenario(
        key="B",
        name="Scenario B — Unsupported superiority claim",
        intent="A flawed draft claims Paper B is universally superior because its accuracy is higher.",
        query="Which of the selected studies detects intrusions better, and can that be concluded from the reported accuracy?",
        fixture_letters=["A", "B"],
        fault_injections=["unsupported_superiority"],
        expected="Superiority claim rejected, corrected statement re-verified, report shows both.",
    ),
    "C": Scenario(
        key="C",
        name="Scenario C — Missing evidence",
        intent="Asks for a result that is not present in the indexed evidence (TON-IoT F1 / FPR).",
        query="What F1-score and false positive rate does the proposed detection model achieve on the TON-IoT dataset?",
        fixture_letters=["A", "B", "D"],
        expected="Targeted retrieval, no invented number, escalation to human review.",
    ),
    "D": Scenario(
        key="D",
        name="Scenario D — Contradictory evidence",
        intent="Two synthetic studies report incompatible accuracy on the same dataset under matching conditions.",
        query="Compare the reported accuracy of the selected studies on CIC-IDS2017.",
        fixture_letters=["A", "C"],
        expected="Both conflicting values preserved with citations; unresolved issue escalated.",
    ),
    "E": Scenario(
        key="E",
        name="Scenario E — Invalid citation",
        intent="A controlled draft cites an evidence ID that does not exist.",
        query="Compare the reported accuracy and datasets of the selected studies.",
        fixture_letters=["A", "B"],
        fault_injections=["invalid_citation"],
        expected="Deterministic citation validator rejects the claim; it never reaches the report.",
    ),
}


def fixture_map(manager: DocumentManager, ingest_missing: bool = True) -> dict[str, str]:
    """Ensure the synthetic fixtures are indexed; return letter → paper_id."""
    documents = manager.list_documents()
    mapping: dict[str, str] = {}
    for meta in documents:
        match = TITLE_RE.search(meta.title)
        if match and meta.status.value == "indexed":
            mapping.setdefault(match.group(1), meta.paper_id)

    if not ingest_missing:
        return mapping

    for path in sorted(Path(SYNTHETIC_DIR).glob("*.md")):
        letter_match = re.search(r"synthetic_study_([a-z])", path.stem)
        if not letter_match:
            continue
        letter = letter_match.group(1).upper()
        if letter in mapping:
            continue
        report = manager.ingest_path(
            path,
            kind=PaperKind.SYNTHETIC,
            synthetic_label="CONTROLLED SYNTHETIC FIXTURE — not published research",
        )
        if report.meta and report.meta.status.value == "indexed":
            mapping[letter] = report.meta.paper_id
    return mapping


def run_scenario(
    scenario_key: str,
    manager: DocumentManager,
    workflow: ResearchWorkflow,
    session_id: str,
) -> tuple[dict[str, Any] | None, str | None]:
    scenario = SCENARIOS.get(scenario_key)
    if scenario is None:
        return None, f"Unknown scenario '{scenario_key}'."
    mapping = fixture_map(manager)
    paper_ids = [mapping[letter] for letter in scenario.fixture_letters if letter in mapping]
    if len(paper_ids) < len(scenario.fixture_letters):
        missing = [letter for letter in scenario.fixture_letters if letter not in mapping]
        return None, (
            "Synthetic fixtures are missing for: "
            + ", ".join(missing)
            + ". Use 'Load sample documents' in the Paper Library."
        )
    state = workflow.run(
        query=scenario.query,
        paper_ids=paper_ids,
        session_id=session_id,
        mode="compare",
        fault_injections=scenario.fault_injections,
    )
    return state, None


def scenario_brief() -> list[dict[str, str]]:
    return [
        {
            "key": scenario.key,
            "name": scenario.name,
            "intent": scenario.intent,
            "expected": scenario.expected,
        }
        for scenario in SCENARIOS.values()
    ]
