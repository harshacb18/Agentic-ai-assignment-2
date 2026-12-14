"""SQLite persistence round-trips."""

from __future__ import annotations

from schemas.models import (
    AgentLog,
    Claim,
    ClaimVerification,
    DocumentMeta,
    Evidence,
    HumanDecision,
    HumanDecisionType,
    HumanReviewRequest,
    PaperKind,
    ReportArtifact,
    RunRecord,
    VerificationStatus,
    WorkflowStatus,
    utc_now,
)


def test_paper_roundtrip(repo):
    meta = DocumentMeta(
        paper_id="paper-1",
        title="A paper",
        filename="a.pdf",
        authors=["A. Author"],
        year=2024,
        sha256="abc",
        kind=PaperKind.GENUINE,
        chunk_count=5,
    )
    repo.save_paper(meta)
    loaded = repo.get_paper("paper-1")
    assert loaded.title == "A paper"
    assert loaded.authors == ["A. Author"]
    assert repo.list_papers()[0].paper_id == "paper-1"
    repo.delete_paper("paper-1")
    assert repo.get_paper("paper-1") is None


def test_run_state_roundtrip(repo):
    record = RunRecord(
        run_id="RUN-1",
        session_id="s",
        query="q",
        mode="compare",
        status=WorkflowStatus.RUNNING,
        created_at=utc_now(),
        updated_at=utc_now(),
        paper_ids=["p1"],
    )
    repo.create_run(record, state={"user_query": "q", "revision_count": 2})
    repo.update_run("RUN-1", status=WorkflowStatus.COMPLETED, revision_count=2, routing="APPROVE", state={"ok": True})
    loaded = repo.get_run("RUN-1")
    assert loaded["status"] == "completed"
    assert loaded["routing"] == "APPROVE"
    assert loaded["state"]["ok"] is True
    assert repo.list_runs()[0]["run_id"] == "RUN-1"


def test_logs_claims_evidence_roundtrip(repo):
    repo.add_log(AgentLog(run_id="RUN-1", agent="Retrieval Agent", status="success", duration_ms=12, output_summary="ok"))
    repo.add_log(AgentLog(run_id="RUN-1", agent="Analysis Agent", status="success", duration_ms=20, output_summary="ok"))
    logs = repo.list_logs("RUN-1")
    assert [log.agent for log in logs] == ["Retrieval Agent", "Analysis Agent"]

    evidence = Evidence(
        evidence_id="EV-1",
        paper_id="p1",
        paper_title="Paper",
        filename="p.pdf",
        page_number=3,
        chunk_id="c1",
        passage="text",
        score=0.5,
    )
    repo.save_evidence("RUN-1", [evidence])
    assert repo.get_evidence("RUN-1")["EV-1"].page_number == 3

    claim = Claim(claim_id="CLM-1", text="claim", dimension="reported_results", evidence_ids=["EV-1"])
    verification = ClaimVerification(
        claim_id="CLM-1", status=VerificationStatus.VERIFIED, reason="ok", supporting_evidence_ids=["EV-1"]
    )
    repo.save_claims("RUN-1", [claim], {"CLM-1": verification})
    stored = repo.get_claims("RUN-1")
    assert stored[0][0].claim_id == "CLM-1"
    assert stored[0][1].status == VerificationStatus.VERIFIED


def test_report_and_review_roundtrip(repo):
    report = ReportArtifact(report_id="RPT-1", run_id="RUN-1", title="T", markdown="# T")
    repo.save_report(report)
    assert repo.get_report("RPT-1").title == "T"
    assert repo.list_reports()[0].report_id == "RPT-1"

    review = HumanReviewRequest(review_id="HR-1", run_id="RUN-1", claim_id="CLM-1", reason="unsupported")
    repo.save_review(review)
    assert repo.list_reviews(status="pending")[0].review_id == "HR-1"

    decision = HumanDecision(review_id="HR-1", decision=HumanDecisionType.EXCLUDE_CLAIM, claim_id="CLM-1")
    repo.add_decision(decision)
    repo.resolve_review("HR-1")
    assert repo.list_decisions("HR-1")[0].decision == HumanDecisionType.EXCLUDE_CLAIM
    assert repo.list_reviews(status="pending") == []


def test_stats_are_consistent(repo):
    stats = repo.stats()
    assert stats["papers"] == 0
    assert stats["pending_reviews"] == 0
    assert "verified_claims" in stats
