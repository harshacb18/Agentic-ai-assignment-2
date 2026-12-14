"""LangGraph orchestration of the four agents with conditional routing and human review."""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path
from typing import Any, Callable

from langgraph.graph import END, START, StateGraph

from agents.analysis_agent import AnalysisAgent
from agents.base_agent import AgentContext, append_log
from agents.report_agent import ReportAgent
from agents.retrieval_agent import RetrievalAgent
from agents.verification_agent import VerificationAgent
from config.settings import DATA_DIR, Settings, get_settings
from rag.document_manager import DocumentManager
from rag.retriever import DEFAULT_DIMENSIONS
from schemas.models import (
    AgentLog,
    Claim,
    HumanDecision,
    HumanDecisionType,
    HumanReviewRequest,
    IntegrityCheck,
    PaperKind,
    RoutingDecision,
    RunRecord,
    VerificationReport,
    VerificationStatus,
    WorkflowStatus,
    new_id,
    utc_now,
)
from services.citation_validator import CitationValidator
from services.llm_provider import BaseProvider, get_provider
from services.persistence import Repository
from services.security import safe_summary
from workflows.human_review import HumanReviewService
from workflows.routing import (
    NODE_ANALYSIS,
    NODE_HUMAN,
    NODE_REPORT,
    NODE_RETRIEVAL,
    decide_routing,
    next_node,
)
from workflows.state import (
    ResearchState,
    claim_list,
    dump_claims,
    dump_reviews,
    evidence_list,
    evidence_map,
    initial_state,
    report_from_state,
    verification_from_state,
)

CHECKPOINT_DB = Path(DATA_DIR) / "runtime" / "langgraph_checkpoints.db"

NODE_VALIDATE = "validate_request"
NODE_VERIFICATION = "verification_agent"
NODE_INTEGRITY = "integrity_check"


class ResearchWorkflow:
    """Compiles and runs the PaperLens LangGraph state machine."""

    def __init__(
        self,
        settings: Settings | None = None,
        manager: DocumentManager | None = None,
        repository: Repository | None = None,
        provider: BaseProvider | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.repo = repository or Repository()
        self.manager = manager or DocumentManager(settings=self.settings, repository=self.repo)
        self.provider = provider or get_provider(self.settings)
        self.review_service = HumanReviewService(self.repo)
        self.context: AgentContext | None = None
        self.checkpointer = self._build_checkpointer()
        self.graph = self._build_graph()

    # ------------------------------------------------------------- checkpointing
    @staticmethod
    def _build_checkpointer():  # type: ignore[no-untyped-def]
        try:
            from langgraph.checkpoint.sqlite import SqliteSaver

            CHECKPOINT_DB.parent.mkdir(parents=True, exist_ok=True)
            connection = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
            return SqliteSaver(connection)
        except Exception:  # pragma: no cover - fallback when the plugin is missing
            from langgraph.checkpoint.memory import MemorySaver

            return MemorySaver()

    # ------------------------------------------------------------------- build
    def _build_graph(self):  # type: ignore[no-untyped-def]
        builder = StateGraph(ResearchState)
        builder.add_node(NODE_VALIDATE, self._node_validate)
        builder.add_node(NODE_RETRIEVAL, self._node_retrieval)
        builder.add_node(NODE_ANALYSIS, self._node_analysis)
        builder.add_node(NODE_VERIFICATION, self._node_verification)
        builder.add_node(NODE_HUMAN, self._node_human_review)
        builder.add_node(NODE_REPORT, self._node_report)
        builder.add_node(NODE_INTEGRITY, self._node_integrity)

        builder.add_edge(START, NODE_VALIDATE)
        builder.add_conditional_edges(
            NODE_VALIDATE,
            lambda state: "end" if state.get("workflow_status") == WorkflowStatus.FAILED.value else NODE_RETRIEVAL,
            {"end": END, NODE_RETRIEVAL: NODE_RETRIEVAL},
        )
        builder.add_edge(NODE_RETRIEVAL, NODE_ANALYSIS)
        builder.add_edge(NODE_ANALYSIS, NODE_VERIFICATION)
        builder.add_conditional_edges(
            NODE_VERIFICATION,
            lambda state: next_node(state, self.settings),
            {
                NODE_REPORT: NODE_REPORT,
                NODE_ANALYSIS: NODE_ANALYSIS,
                NODE_RETRIEVAL: NODE_RETRIEVAL,
                NODE_HUMAN: NODE_HUMAN,
            },
        )
        builder.add_edge(NODE_HUMAN, END)
        builder.add_edge(NODE_REPORT, NODE_INTEGRITY)
        builder.add_edge(NODE_INTEGRITY, END)
        return builder.compile(checkpointer=self.checkpointer)

    # ------------------------------------------------------------------ context
    def _ensure_context(self, state: dict[str, Any]) -> AgentContext:
        paper_ids = list(state.get("selected_paper_ids", []))
        papers = self.manager.lookup(paper_ids)
        self.context = AgentContext.build(
            run_id=state.get("run_id", "run"),
            papers=papers,
            settings=self.settings,
            manager=self.manager,
            repo=self.repo,
            provider=self.provider,
        )
        return self.context

    def _agent(self, state: dict[str, Any], cls) -> dict[str, Any]:  # type: ignore[no-untyped-def]
        context = self._ensure_context(state)
        return cls(context).run(state)

    # -------------------------------------------------------------------- nodes
    def _node_validate(self, state: ResearchState) -> dict[str, Any]:
        started = time.perf_counter()
        errors: list[str] = []
        warnings: list[str] = []
        query = (state.get("user_query") or "").strip()
        if len(query) < 5:
            errors.append("The research question is too short (minimum 5 characters).")
        paper_ids = list(state.get("selected_paper_ids", []))
        papers = self.manager.lookup(paper_ids)
        if not paper_ids:
            errors.append("Select at least one indexed paper.")
        if len(paper_ids) > self.settings.max_papers_per_request:
            errors.append(f"Too many papers selected (maximum {self.settings.max_papers_per_request}).")
        missing = [pid for pid in paper_ids if pid not in papers]
        if missing:
            errors.append("Some selected papers are no longer in the library: " + ", ".join(missing))
        not_indexed = [meta.title for meta in papers.values() if meta.status.value != "indexed"]
        if not_indexed:
            errors.append("These documents are not indexed: " + "; ".join(not_indexed))
        if any(meta.kind == PaperKind.SYNTHETIC for meta in papers.values()):
            warnings.append(
                "This run includes controlled synthetic fixtures; they are labelled and are not published research."
            )
        if state.get("mode") == "compare" and len(papers) < 2:
            warnings.append("A single paper cannot be compared; the run continues as a single-paper analysis.")

        entry = AgentLog(
            log_id=new_id("LOG"),
            run_id=state.get("run_id", "run"),
            agent="Request Validator",
            status="failed" if errors else "success",
            duration_ms=int((time.perf_counter() - started) * 1000),
            input_summary=safe_summary(f"query='{query}' papers={len(paper_ids)} mode={state.get('mode')}"),
            output_summary=safe_summary("errors: " + "; ".join(errors) if errors else f"validated ({len(papers)} indexed papers)"),
            details={"errors": errors, "warnings": warnings},
        )
        self.repo.add_log(entry)
        update: dict[str, Any] = {
            "agent_logs": append_log(state.get("agent_logs"), entry),
            "errors": errors,
            "evidence_limitations": warnings,
        }
        if errors:
            update["workflow_status"] = WorkflowStatus.FAILED.value
            self.repo.update_run(state.get("run_id", ""), status=WorkflowStatus.FAILED, state=dict(state))
        return update

    def _node_retrieval(self, state: ResearchState) -> dict[str, Any]:
        return self._agent(state, RetrievalAgent)

    def _node_analysis(self, state: ResearchState) -> dict[str, Any]:
        return self._agent(state, AnalysisAgent)

    def _node_verification(self, state: ResearchState) -> dict[str, Any]:
        update = self._agent(state, VerificationAgent)
        merged = {**state, **update}
        verification = VerificationReport.model_validate(update["verification"]) if update.get("verification") else None
        # Recompute routing with the merged counters so loop limits are enforced centrally.
        decision = decide_routing(
            verification,
            revision_count=int(merged.get("revision_count", 0)),
            retrieval_attempts=int(merged.get("retrieval_attempt_count", 0)),
            settings=self.settings,
            has_evidence=bool(merged.get("evidence")),
            insufficient_evidence=bool(merged.get("insufficient_evidence")),
        )
        update["routing"] = decision.value
        if verification:
            verification.routing = decision
            update["verification"] = verification.model_dump(mode="json")

        if decision == RoutingDecision.REQUEST_REVISION:
            update["revision_count"] = int(merged.get("revision_count", 0)) + 1
            update["revision_history"] = list(state.get("revision_history", [])) + [
                {
                    "iteration": int(merged.get("revision_count", 0)) + 1,
                    "reason": "Verification Agent requested a revision.",
                    "instructions": verification.revision_instructions if verification else [],
                }
            ]
        self.repo.update_run(
            state.get("run_id", ""),
            revision_count=int(update.get("revision_count", merged.get("revision_count", 0))),
            retrieval_attempts=int(merged.get("retrieval_attempt_count", 0)),
            routing=decision.value,
            state={**merged, **update},
        )
        return update

    def _node_human_review(self, state: ResearchState) -> dict[str, Any]:
        started = time.perf_counter()
        run_id = state.get("run_id", "run")
        verification = verification_from_state(state)
        evidence = evidence_map(state)
        claims = claim_list(state)
        insufficient = bool(state.get("insufficient_evidence"))
        reason = None
        if insufficient:
            reason = (
                "The retrieved evidence is insufficient to answer the research question. "
                "Attempted retrieval queries: "
                + "; ".join(state.get("retrieval_queries", [])[:4])
                + ". No numerical result was invented."
            )
        reviews = self.review_service.create_requests(
            run_id,
            verification,
            evidence,
            claims=claims,
            insufficient_reason=reason,
        )
        existing = {review.review_id for review in state.get("human_review_requests", [])}
        all_reviews = list(state.get("human_review_requests", []))
        for review in reviews:
            if review.review_id not in existing:
                all_reviews.append(review.model_dump(mode="json"))

        # A provisional report (supported findings only, clearly marked) is always produced at
        # escalation so the reviewer has something concrete to accept, correct or reject.
        report_update = self._agent({**state, "provisional": True}, ReportAgent)
        carried_logs = report_update.get("agent_logs") or state.get("agent_logs")

        entry = AgentLog(
            log_id=new_id("LOG"),
            run_id=run_id,
            agent="Human Review Node",
            status="warning",
            duration_ms=int((time.perf_counter() - started) * 1000),
            input_summary=safe_summary(f"routing={state.get('routing')} insufficient_evidence={insufficient}"),
            output_summary=safe_summary(
                f"{len(reviews)} review request(s) created; workflow paused for human decision."
            ),
            routing_decision=RoutingDecision.ESCALATE_TO_HUMAN.value,
            revision_count=int(state.get("revision_count", 0)),
            details={"review_ids": [review.review_id for review in reviews], "reason": reason},
        )
        self.repo.add_log(entry)
        update = {
            "human_review_requests": all_reviews,
            "workflow_status": WorkflowStatus.AWAITING_HUMAN_REVIEW.value,
            "provisional": True,
            "agent_logs": append_log(carried_logs, entry),
            "final_report": report_update.get("final_report", state.get("final_report", {})),
            "report_markdown": report_update.get("report_markdown", state.get("report_markdown", "")),
            "final_verified_claims": report_update.get(
                "final_verified_claims", state.get("final_verified_claims", [])
            ),
        }
        self.repo.update_run(
            run_id,
            status=WorkflowStatus.AWAITING_HUMAN_REVIEW,
            state={**state, **update},
        )
        return update

    def _node_report(self, state: ResearchState) -> dict[str, Any]:
        return self._agent(state, ReportAgent)

    def _node_integrity(self, state: ResearchState) -> dict[str, Any]:
        started = time.perf_counter()
        run_id = state.get("run_id", "run")
        evidence = evidence_map(state)
        validator = CitationValidator(evidence)
        verification = verification_from_state(state)
        verified_ids = {
            item.claim_id
            for item in (verification.verifications if verification else [])
            if item.status
            in {
                VerificationStatus.VERIFIED,
                VerificationStatus.PARTIALLY_SUPPORTED,
                VerificationStatus.NOT_COMPARABLE,
            }
        }
        markdown = state.get("report_markdown", "")
        check = validator.validate_report(markdown, verified_ids)
        artifact = report_from_state(state)
        if artifact:
            artifact.integrity_passed = check.passed
            artifact.integrity_notes = check.notes
            artifact.citations_checked = check.citations_checked
            if not check.passed:
                artifact.provisional = True
                banner = (
                    "\n> **FINAL INTEGRITY CHECK FAILED — this report is not publishable.** "
                    + " ".join(check.notes)
                    + "\n"
                )
                artifact.markdown = markdown.replace("\n", "\n" + banner, 1)
                markdown = artifact.markdown
            self.repo.save_report(artifact)

        entry = AgentLog(
            log_id=new_id("LOG"),
            run_id=run_id,
            agent="Final Integrity Check",
            status="success" if check.passed else "failed",
            duration_ms=int((time.perf_counter() - started) * 1000),
            input_summary=safe_summary(f"report_citations_scanned={len(markdown)} chars"),
            output_summary=(
                f"{check.citations_checked} citations resolved; integrity "
                + ("passed" if check.passed else f"failed ({'; '.join(check.notes)})")
            ),
            revision_count=int(state.get("revision_count", 0)),
            details={
                "invalid_evidence_ids": check.invalid_evidence_ids,
                "unverified_claims": check.unverified_claims,
                "passed": check.passed,
            },
        )
        self.repo.add_log(entry)
        update: dict[str, Any] = {
            "integrity": check.model_dump(mode="json"),
            "agent_logs": append_log(state.get("agent_logs"), entry),
            "provisional": bool(artifact.provisional) if artifact else bool(state.get("provisional")),
        }
        if artifact:
            update["final_report"] = artifact.model_dump(mode="json")
            update["report_markdown"] = markdown
        final_state = {**state, **update}
        final_state["workflow_status"] = WorkflowStatus.COMPLETED.value
        update["workflow_status"] = WorkflowStatus.COMPLETED.value
        self.repo.update_run(run_id, status=WorkflowStatus.COMPLETED, state=final_state)
        return update

    # --------------------------------------------------------------------- run
    def run(
        self,
        query: str,
        paper_ids: list[str],
        dimensions: list[str] | None = None,
        mode: str = "compare",
        session_id: str = "default",
        fault_injections: list[str] | None = None,
        run_id: str | None = None,
    ) -> dict[str, Any]:
        run_id = run_id or new_id("RUN")
        papers = self.manager.lookup(paper_ids)
        state = initial_state(
            run_id=run_id,
            session_id=session_id,
            query=query,
            paper_ids=paper_ids,
            dimensions=dimensions or list(DEFAULT_DIMENSIONS),
            mode=mode,
            fault_injections=fault_injections,
        )
        self.repo.create_run(
            RunRecord(
                run_id=run_id,
                session_id=session_id,
                query=query,
                mode=mode,
                status=WorkflowStatus.RUNNING,
                created_at=state["started_at"],
                updated_at=utc_now(),
                paper_ids=paper_ids,
            ),
            state=dict(state),
        )
        self.context = AgentContext.build(
            run_id=run_id,
            papers=papers,
            settings=self.settings,
            manager=self.manager,
            repo=self.repo,
            provider=self.provider,
        )
        try:
            final = self.graph.invoke(
                state,
                config={"configurable": {"thread_id": run_id}, "recursion_limit": 50},
            )
        except Exception as exc:
            message = f"Workflow failed: {exc}"
            self.repo.update_run(run_id, status=WorkflowStatus.FAILED, state={**state, "errors": [message]})
            state["errors"] = list(state.get("errors", [])) + [message]
            state["workflow_status"] = WorkflowStatus.FAILED.value
            return dict(state)

        final_state = dict(final)
        status = WorkflowStatus.AWAITING_HUMAN_REVIEW if final_state.get("workflow_status") == WorkflowStatus.AWAITING_HUMAN_REVIEW.value else WorkflowStatus.COMPLETED
        if final_state.get("workflow_status") == WorkflowStatus.FAILED.value:
            status = WorkflowStatus.FAILED
        self.repo.update_run(
            run_id,
            status=status,
            revision_count=int(final_state.get("revision_count", 0)),
            retrieval_attempts=int(final_state.get("retrieval_attempt_count", 0)),
            routing=final_state.get("routing") or None,
            state=final_state,
        )
        return final_state

    # ------------------------------------------------------------------ resume
    def resume(
        self,
        run_id: str,
        decisions: list[HumanDecision] | None = None,
        extra_paper_ids: list[str] | None = None,
        allow_retrieval_cycle: bool = True,
    ) -> dict[str, Any]:
        """Resume a paused run after human decisions (persisted-state resumption)."""
        record = self.repo.get_run(run_id)
        if record is None:
            raise ValueError(f"Unknown run '{run_id}'.")
        state: dict[str, Any] = dict(record.get("state") or {})
        if not state:
            raise ValueError("The run has no persisted state to resume.")
        paper_ids = list(dict.fromkeys(list(state.get("selected_paper_ids", [])) + list(extra_paper_ids or [])))
        state["selected_paper_ids"] = paper_ids
        papers = self.manager.lookup(paper_ids)
        self.context = AgentContext.build(
            run_id=run_id,
            papers=papers,
            settings=self.settings,
            manager=self.manager,
            repo=self.repo,
            provider=self.provider,
        )

        decisions = decisions or [
            decision
            for review in self.review_service.pending(run_id)
            for decision in self.repo.list_decisions(review.review_id)
        ]
        reviews = [HumanReviewRequest.model_validate(item) for item in state.get("human_review_requests", [])]
        verification = verification_from_state(state)
        verifications = {item.claim_id: item for item in verification.verifications} if verification else {}
        claims = claim_list(state)
        outcome = HumanReviewService.apply_decisions(claims, verifications, decisions, reviews)

        state["human_decisions"] = [decision.model_dump(mode="json") for decision in decisions]
        state["excluded_claim_ids"] = outcome["excluded_claim_ids"]
        state["accepted_limitations"] = outcome["accepted_limitations"]
        state["reviewer_notes"] = outcome["reviewer_notes"]
        state["provisional"] = bool(
            [review for review in reviews if not review.resolved_at]
        ) or outcome["reject_conclusion"]

        if outcome["needs_more_evidence"] and allow_retrieval_cycle:
            requests = [
                decision.reviewer_note
                for decision in decisions
                if decision.decision
                in {HumanDecisionType.REQUEST_ADDITIONAL_EVIDENCE, HumanDecisionType.SUBMIT_SOURCE}
                and decision.reviewer_note
            ]
            state["retrieval_requests"] = requests or ["additional supporting evidence for the disputed claim"]
            state["retrieval_attempt_count"] = max(1, int(state.get("retrieval_attempt_count", 1)))
            state = {**state, **self._node_retrieval(state)}
            state = {**state, **self._node_analysis(state)}
            state = {**state, **self._node_verification(state)}
            state["retrieval_requests"] = []
            if state.get("insufficient_evidence"):
                # The reviewer asked for more evidence and it is still missing: the report
                # must stay provisional rather than being silently upgraded.
                state["provisional"] = True
                state["reviewer_notes"] = list(state.get("reviewer_notes", [])) + [
                    "Additional retrieval requested by the reviewer did not resolve the evidence gap."
                ]

        state = {**state, **self._node_report(state)}
        state = {**state, **self._node_integrity(state)}
        state["workflow_status"] = WorkflowStatus.COMPLETED.value
        self.repo.update_run(
            run_id,
            status=WorkflowStatus.COMPLETED,
            revision_count=int(state.get("revision_count", 0)),
            retrieval_attempts=int(state.get("retrieval_attempt_count", 0)),
            routing=state.get("routing") or None,
            state=state,
        )
        return state
