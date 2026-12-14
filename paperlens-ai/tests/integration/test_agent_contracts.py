"""Agent-to-agent data passing and structured execution traces."""

from __future__ import annotations

from schemas.models import Claim, ComparisonMatrix, Evidence, VerificationReport


def test_all_four_agents_execute_and_log(workflow, fixtures):
    state = workflow.run(
        query="Compare the detection methods and reported accuracy of the selected studies.",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-agents",
    )
    agents = [log["agent"] for log in state["agent_logs"]]
    for expected in ("Retrieval Agent", "Analysis Agent", "Verification Agent", "Report Agent"):
        assert expected in agents
    assert "Final Integrity Check" in agents
    assert "Request Validator" in agents

    for log in state["agent_logs"]:
        assert log["run_id"] == state["run_id"]
        assert log["duration_ms"] >= 0
        assert log["input_summary"]
        assert log["output_summary"]


def test_evidence_objects_are_schema_complete(workflow, fixtures):
    state = workflow.run(
        query="Compare reported accuracy and datasets.",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-evidence",
    )
    assert state["evidence"]
    for raw in state["evidence"]:
        item = Evidence.model_validate(raw)
        assert item.evidence_id
        assert item.paper_id and item.paper_title and item.filename
        assert item.page_number >= 1
        assert item.chunk_id
        assert item.passage
        assert 0.0 <= item.score <= 1.0


def test_claims_and_verification_are_linked(workflow, fixtures):
    state = workflow.run(
        query="Compare reported accuracy and datasets.",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-linked",
    )
    claims = [Claim.model_validate(item) for item in state["draft_claims"]]
    report = VerificationReport.model_validate(state["verification"])
    assert len(report.verifications) == len(claims)
    assert {item.claim_id for item in report.verifications} == {claim.claim_id for claim in claims}
    assert report.routing.value == state["routing"]

    matrix = ComparisonMatrix.model_validate(state["comparison_matrix"])
    assert matrix.dimensions and matrix.cells


def test_published_findings_and_interpretation_are_separated(workflow, fixtures):
    state = workflow.run(
        query="Compare reported accuracy and datasets.",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-kinds",
    )
    kinds = {claim["kind"] for claim in state["draft_claims"]}
    assert "published_finding" in kinds
    assert "interpretation" in kinds
    assert "AI-generated" in state["report_markdown"]


def test_report_does_not_include_unverified_claims(workflow, fixtures):
    state = workflow.run(
        query="Which study performs better?",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-unverified",
        fault_injections=["unsupported_superiority"],
    )
    rejected = [
        verdict for entry in state["verification_history"] for verdict in entry.get("rejected", [])
    ]
    assert rejected, "the injected superiority claim should have been rejected"
    # The rejected *wording* must not be presented as a finding in the report.
    assert "universally superior" not in state["report_markdown"].lower()
    assert "proving it is the better method" not in state["report_markdown"].lower()


def test_workflow_checkpoints_are_written(workflow, fixtures):
    from workflows.research_graph import CHECKPOINT_DB

    state = workflow.run(
        query="Compare reported accuracy.",
        paper_ids=[fixtures["A"], fixtures["B"]],
        session_id="t-checkpoint",
    )
    assert CHECKPOINT_DB.exists()
    assert CHECKPOINT_DB.stat().st_size > 0
    assert state["run_id"]
