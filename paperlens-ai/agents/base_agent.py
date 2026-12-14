"""Shared agent plumbing: execution context, timing, structured logging."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from config.settings import Settings, get_settings
from rag.document_manager import DocumentManager
from rag.retriever import Retriever
from schemas.models import AgentLog, DocumentMeta, new_id
from services.llm_provider import BaseProvider, get_provider
from services.persistence import Repository
from services.security import safe_summary


@dataclass
class AgentContext:
    """Everything an agent needs; constructed once per workflow run."""

    run_id: str
    run_tag: str
    settings: Settings
    provider: BaseProvider
    manager: DocumentManager
    retriever: Retriever
    repo: Repository
    papers: dict[str, DocumentMeta] = field(default_factory=dict)

    @classmethod
    def build(
        cls,
        run_id: str,
        papers: dict[str, DocumentMeta] | None = None,
        settings: Settings | None = None,
        manager: DocumentManager | None = None,
        repo: Repository | None = None,
        provider: BaseProvider | None = None,
    ) -> "AgentContext":
        settings = settings or get_settings()
        manager = manager or DocumentManager(settings=settings, repository=repo)
        return cls(
            run_id=run_id,
            run_tag=run_id.split("-")[-1][:8] if run_id else "run",
            settings=settings,
            provider=provider or get_provider(settings),
            manager=manager,
            retriever=Retriever(manager.store, settings),
            repo=repo or manager.repo,
            papers=papers or {},
        )


class BaseAgent:
    name = "agent"
    description = ""

    def __init__(self, context: AgentContext) -> None:
        self.context = context

    # ---------------------------------------------------------------- logging
    def log(
        self,
        *,
        status: str,
        input_summary: str,
        output_summary: str,
        duration_ms: int,
        evidence_ids: list[str] | None = None,
        routing_decision: str | None = None,
        revision_count: int = 0,
        details: dict[str, Any] | None = None,
    ) -> AgentLog:
        entry = AgentLog(
            log_id=new_id("LOG"),
            run_id=self.context.run_id,
            agent=self.name,
            status=status,  # type: ignore[arg-type]
            duration_ms=int(duration_ms),
            input_summary=safe_summary(input_summary),
            output_summary=safe_summary(output_summary),
            evidence_ids=list(evidence_ids or [])[:60],
            routing_decision=routing_decision,
            revision_count=revision_count,
            details=details or {},
        )
        try:
            self.context.repo.add_log(entry)
        except Exception:  # pragma: no cover - logging must never break a run
            pass
        return entry

    @staticmethod
    def timer() -> float:
        return time.perf_counter()

    @staticmethod
    def elapsed_ms(started: float) -> int:
        return int((time.perf_counter() - started) * 1000)


def append_log(state_logs: list[dict[str, Any]] | None, entry: AgentLog) -> list[dict[str, Any]]:
    logs = list(state_logs or [])
    logs.append(entry.model_dump(mode="json"))
    return logs
