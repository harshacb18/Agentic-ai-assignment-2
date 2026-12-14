"""End-to-end agent workflow: demonstrations A–E and bounded loops."""

from __future__ import annotations

from schemas.models import VerificationStatus
from services.llm_provider import MockProvider
from workflows.research_graph import ResearchWorkflow


def make_workflow(settings, manager, repo) -> ResearchWorkflow:
    return ResearchWorkflow(
        settings=settings, manager=manager, repository=repo, provider=MockProvider(settings)
    )

QUERY_A = (
    "Compare the detection methods, datasets and reported accuracy of the selected studies, "
    "and state whether their reported results are directly comparable."
)


def _evidence_ids(state) -> set[str]:
    return {item["evidence_id"] for item in state.get("evidence", [])}


def test_scenario_a_successful_comparison(workflow, fixtures):
    state = workflow.run(query=QUERY_A, paper_ids=[fixtures["A"], fixtures["B"], fixtures["D"]], session_id="t-a")

    assert state["workflow_status"] == "completed"
    assert state["routing"] == "APPROVE"
    assert state["revision_count"] == 0
    assert state["evidence"], "no evidence retrieved"
    assert all(item["paper_id"] in fixtures.values() for item in state["evidence"])

    # Every paper contributed evidence (no single paper domination).
    retrieved_papers = {item["paper_id"] for item in state["evidence"]}
    assert retrieved_papers == {fixtures["A"], fixtures["B"], fixtures["D"]}

    # Every claim cites existing evidence.
    evidence_ids = _evidence_ids(state)
    for claim in state["draft_claims"]:
        assert claim["evidence_ids"], claim
        assert set(claim["evidence_ids"]) <= evidence_ids

    # Report generated and integrity verified.
    markdown = state["report_markdown"]
    assert "## 5. Research comparison matrix" in markdown
    assert "## 17. Verification audit summary" in markdown
    assert "EV-" in markdown
    assert state["integrity"]["passed"] is True
    assert not state["provisional"]


def test_scenario_b_corrects_unsupported_superiority(workflow, fixtures):
    state = workflow.run(
        query="Which of the selected studies detects intrusions better?",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-b",
        fault_injections=["unsupported_superiority"],
    )

    assert state["revision_count"] >= 1
    first_pass = state["verification_history"][0]
    rejected = first_pass["rejected"]
    assert rejected, "the injected superiority claim was not rejected"
    verdict = rejected[0]
    assert verdict["status"] == "UNSUPPORTED"
    assert "superior" in (verdict["original_text"] or "").lower()
    assert "datasets" in verdict["reason"].lower()
    assert verdict["suggested_correction"]

    # The correction was produced by the real revision loop and re-verified.
    corrected = state["corrected_claims"]
    assert corrected
    assert corrected[0]["revised_from"] == verdict["claim_id"]
    assert "does not establish superiority" in corrected[0]["text"].lower()

    statuses = {item["claim_id"]: item["status"] for item in state["verification"]["verifications"]}
    assert statuses[corrected[0]["claim_id"]] in {"VERIFIED", "PARTIALLY_SUPPORTED"}

    # The rejected wording must not survive in the final report.
    assert "universally superior" not in state["report_markdown"].lower()
    assert state["routing"] == "APPROVE"


def test_scenario_c_missing_evidence_escalates_without_inventing(workflow, fixtures):
    state = workflow.run(
        query="What F1-score does the proposed model achieve on the TON-IoT dataset?",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-c",
    )

    assert state["retrieval_attempt_count"] == workflow.settings.max_retrieval_attempts
    assert state["routing"] == "ESCALATE_TO_HUMAN"
    assert state["workflow_status"] == "awaiting_human_review"
    assert state["provisional"] is True
    assert state["human_review_requests"], "no human review request was created"
    # A clearly marked provisional report is produced at escalation.
    assert "PROVISIONAL REPORT" in state["report_markdown"]
    reason = state["human_review_requests"][0]["reason"].lower()
    assert "insufficient" in reason or "ton-iot" in reason

    # No invented TON-IoT result anywhere.
    for claim in state["draft_claims"]:
        for number in claim["numerical_results"]:
            assert (number.get("dataset") or "").lower() != "ton-iot"


def test_scenario_d_contradiction_preserves_both_sources(workflow, fixtures):
    state = workflow.run(
        query="Compare the reported accuracy of the selected studies on CIC-IDS2017.",
        paper_ids=[fixtures["A"], fixtures["C"]],
        session_id="t-d",
    )

    assert state["routing"] == "ESCALATE_TO_HUMAN"
    assert state["contradictions"], "contradiction not detected"
    contradiction = state["contradictions"][0]
    assert contradiction["metric"] == "accuracy"
    assert len({round(value, 2) for value in contradiction["values"]}) >= 2
    assert len(contradiction["evidence_ids"]) >= 2

    statuses = [item["status"] for item in state["verification"]["verifications"]]
    assert "CONTRADICTORY" in statuses
    assert state["human_review_requests"]


def test_scenario_e_invalid_citation_rejected(workflow, fixtures):
    state = workflow.run(
        query="Compare the reported accuracy and datasets of the selected studies.",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-e",
        fault_injections=["invalid_citation"],
    )

    first_pass = state["verification_history"][0]
    rejected = [
        item for item in first_pass["rejected"] if "EV-INVALID-9999" in (item["reason"] or "")
    ]
    assert rejected, "invalid citation was not rejected"
    assert state["revision_count"] >= 1
    assert "EV-INVALID-9999" not in state["report_markdown"]
    assert state["integrity"]["passed"] is True


def test_revision_loop_respects_configured_limit(settings, manager, repo, fixtures):
    settings.max_revisions = 0
    settings.max_retrieval_attempts = 1
    workflow = make_workflow(settings, manager, repo)
    state = workflow.run(
        query="Which study performs better?",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-limit",
        fault_injections=["unsupported_superiority"],
    )
    assert state["revision_count"] == 0
    assert state["routing"] == "ESCALATE_TO_HUMAN"
    assert state["workflow_status"] == "awaiting_human_review"


def test_retrieval_loop_respects_configured_limit(settings, manager, repo, fixtures):
    settings.max_retrieval_attempts = 2
    workflow = make_workflow(settings, manager, repo)
    state = workflow.run(
        query="What F1-score does the proposed model achieve on the TON-IoT dataset?",
        paper_ids=[fixtures["A"]],
        session_id="t-limit-r",
    )
    assert state["retrieval_attempt_count"] == 2
    assert state["routing"] == "ESCALATE_TO_HUMAN"


def test_workflow_rejects_invalid_request(workflow, fixtures):
    state = workflow.run(query="hi", paper_ids=[], session_id="t-invalid")
    assert state["workflow_status"] == "failed"
    assert state["errors"]


def test_reports_and_claims_are_persisted(workflow, repo, fixtures):
    state = workflow.run(query=QUERY_A, paper_ids=[fixtures["A"], fixtures["B"]], session_id="t-persist")
    stored_logs = repo.list_logs(state["run_id"])
    assert len(stored_logs) >= 5
    assert repo.list_reports()[0].run_id == state["run_id"]
    claims = repo.get_claims(state["run_id"])
    assert claims and claims[0][1] is not None
