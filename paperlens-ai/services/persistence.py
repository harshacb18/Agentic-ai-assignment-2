"""SQLite persistence for documents, runs, agent traces, claims, reports and reviews."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Any, Iterator

from config.settings import DB_PATH
from schemas.models import (
    AgentLog,
    Claim,
    ClaimVerification,
    DocumentMeta,
    Evidence,
    HumanDecision,
    HumanReviewRequest,
    ReportArtifact,
    RunRecord,
    WorkflowStatus,
    utc_now,
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS papers (
    paper_id TEXT PRIMARY KEY,
    status TEXT,
    added_at TEXT,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    session_id TEXT,
    query TEXT,
    mode TEXT,
    status TEXT,
    created_at TEXT,
    updated_at TEXT,
    revision_count INTEGER DEFAULT 0,
    retrieval_attempts INTEGER DEFAULT 0,
    routing TEXT,
    paper_ids TEXT,
    state TEXT
);
CREATE TABLE IF NOT EXISTS logs (
    log_id TEXT PRIMARY KEY,
    run_id TEXT,
    agent TEXT,
    status TEXT,
    started_at TEXT,
    duration_ms INTEGER,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_logs_run ON logs(run_id, started_at);
CREATE TABLE IF NOT EXISTS evidence (
    run_id TEXT,
    evidence_id TEXT,
    payload TEXT NOT NULL,
    PRIMARY KEY (run_id, evidence_id)
);
CREATE TABLE IF NOT EXISTS claims (
    run_id TEXT,
    claim_id TEXT,
    payload TEXT NOT NULL,
    verification TEXT,
    PRIMARY KEY (run_id, claim_id)
);
CREATE TABLE IF NOT EXISTS reports (
    report_id TEXT PRIMARY KEY,
    run_id TEXT,
    created_at TEXT,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reviews (
    review_id TEXT PRIMARY KEY,
    run_id TEXT,
    status TEXT,
    created_at TEXT,
    resolved_at TEXT,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT,
    review_id TEXT,
    created_at TEXT,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS kv (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


class Repository:
    """Small, dependency-free repository.  Opens a short-lived connection per call."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path or DB_PATH)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    # ----------------------------------------------------------------- plumbing
    @contextmanager
    def _cursor(self) -> Iterator[sqlite3.Cursor]:
        with closing(sqlite3.connect(self.db_path, timeout=30.0)) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            try:
                yield conn.cursor()
                conn.commit()
            except Exception:
                conn.rollback()
                raise

    def init_schema(self) -> None:
        with closing(sqlite3.connect(self.db_path, timeout=30.0)) as conn:
            conn.executescript(SCHEMA)
            conn.commit()

    # ------------------------------------------------------------------- papers
    def save_paper(self, meta: DocumentMeta) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO papers(paper_id, status, added_at, payload) VALUES(?,?,?,?) "
                "ON CONFLICT(paper_id) DO UPDATE SET status=excluded.status, payload=excluded.payload",
                (meta.paper_id, meta.status.value, meta.added_at, meta.model_dump_json()),
            )

    def list_papers(self) -> list[DocumentMeta]:
        with self._cursor() as cur:
            cur.execute("SELECT payload FROM papers ORDER BY added_at DESC")
            return [DocumentMeta.model_validate_json(row["payload"]) for row in cur.fetchall()]

    def get_paper(self, paper_id: str) -> DocumentMeta | None:
        with self._cursor() as cur:
            cur.execute("SELECT payload FROM papers WHERE paper_id=?", (paper_id,))
            row = cur.fetchone()
            return DocumentMeta.model_validate_json(row["payload"]) if row else None

    def delete_paper(self, paper_id: str) -> None:
        with self._cursor() as cur:
            cur.execute("DELETE FROM papers WHERE paper_id=?", (paper_id,))

    # --------------------------------------------------------------------- runs
    def create_run(self, record: RunRecord, state: dict[str, Any] | None = None) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT OR REPLACE INTO runs(run_id, session_id, query, mode, status, created_at, updated_at,"
                " revision_count, retrieval_attempts, routing, paper_ids, state) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    record.run_id,
                    record.session_id,
                    record.query,
                    record.mode,
                    record.status.value,
                    record.created_at,
                    record.updated_at,
                    record.revision_count,
                    record.retrieval_attempts,
                    record.routing,
                    json.dumps(record.paper_ids),
                    json.dumps(state or {}, default=str),
                ),
            )

    def update_run(
        self,
        run_id: str,
        *,
        status: WorkflowStatus | None = None,
        revision_count: int | None = None,
        retrieval_attempts: int | None = None,
        routing: str | None = None,
        state: dict[str, Any] | None = None,
    ) -> None:
        fields = ["updated_at=?"]
        values: list[Any] = [utc_now()]
        if status is not None:
            fields.append("status=?")
            values.append(status.value)
        if revision_count is not None:
            fields.append("revision_count=?")
            values.append(revision_count)
        if retrieval_attempts is not None:
            fields.append("retrieval_attempts=?")
            values.append(retrieval_attempts)
        if routing is not None:
            fields.append("routing=?")
            values.append(routing)
        if state is not None:
            fields.append("state=?")
            values.append(json.dumps(state, default=str))
        values.append(run_id)
        with self._cursor() as cur:
            cur.execute(f"UPDATE runs SET {', '.join(fields)} WHERE run_id=?", values)

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        with self._cursor() as cur:
            cur.execute("SELECT * FROM runs WHERE run_id=?", (run_id,))
            row = cur.fetchone()
            if not row:
                return None
            data = dict(row)
            data["paper_ids"] = json.loads(data.get("paper_ids") or "[]")
            data["state"] = json.loads(data.get("state") or "{}")
            return data

    def list_runs(self, limit: int = 25) -> list[dict[str, Any]]:
        with self._cursor() as cur:
            cur.execute("SELECT * FROM runs ORDER BY created_at DESC LIMIT ?", (limit,))
            rows = []
            for row in cur.fetchall():
                data = dict(row)
                data["paper_ids"] = json.loads(data.get("paper_ids") or "[]")
                data.pop("state", None)
                rows.append(data)
            return rows

    # --------------------------------------------------------------------- logs
    def add_log(self, log: AgentLog) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT OR REPLACE INTO logs(log_id, run_id, agent, status, started_at, duration_ms, payload)"
                " VALUES(?,?,?,?,?,?,?)",
                (log.log_id, log.run_id, log.agent, log.status, log.started_at, log.duration_ms, log.model_dump_json()),
            )

    def list_logs(self, run_id: str) -> list[AgentLog]:
        with self._cursor() as cur:
            cur.execute("SELECT payload FROM logs WHERE run_id=? ORDER BY started_at ASC, rowid ASC", (run_id,))
            return [AgentLog.model_validate_json(row["payload"]) for row in cur.fetchall()]

    # ----------------------------------------------------------------- evidence
    def save_evidence(self, run_id: str, evidence: list[Evidence]) -> None:
        with self._cursor() as cur:
            cur.executemany(
                "INSERT OR REPLACE INTO evidence(run_id, evidence_id, payload) VALUES(?,?,?)",
                [(run_id, item.evidence_id, item.model_dump_json()) for item in evidence],
            )

    def get_evidence(self, run_id: str) -> dict[str, Evidence]:
        with self._cursor() as cur:
            cur.execute("SELECT payload FROM evidence WHERE run_id=?", (run_id,))
            return {item.evidence_id: item for item in (Evidence.model_validate_json(r["payload"]) for r in cur.fetchall())}

    def count_evidence(self) -> int:
        with self._cursor() as cur:
            cur.execute("SELECT COUNT(*) AS c FROM evidence")
            return int(cur.fetchone()["c"])

    # ------------------------------------------------------------------- claims
    def save_claims(self, run_id: str, claims: list[Claim], verifications: dict[str, ClaimVerification] | None = None) -> None:
        verifications = verifications or {}
        with self._cursor() as cur:
            for claim in claims:
                verification = verifications.get(claim.claim_id)
                cur.execute(
                    "INSERT OR REPLACE INTO claims(run_id, claim_id, payload, verification) VALUES(?,?,?,?)",
                    (
                        run_id,
                        claim.claim_id,
                        claim.model_dump_json(),
                        verification.model_dump_json() if verification else None,
                    ),
                )

    def get_claims(self, run_id: str) -> list[tuple[Claim, ClaimVerification | None]]:
        with self._cursor() as cur:
            cur.execute("SELECT payload, verification FROM claims WHERE run_id=? ORDER BY rowid", (run_id,))
            rows = []
            for row in cur.fetchall():
                claim = Claim.model_validate_json(row["payload"])
                verification = ClaimVerification.model_validate_json(row["verification"]) if row["verification"] else None
                rows.append((claim, verification))
            return rows

    # ------------------------------------------------------------------ reports
    def save_report(self, report: ReportArtifact) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT OR REPLACE INTO reports(report_id, run_id, created_at, payload) VALUES(?,?,?,?)",
                (report.report_id, report.run_id, report.created_at, report.model_dump_json()),
            )

    def list_reports(self, limit: int = 50) -> list[ReportArtifact]:
        with self._cursor() as cur:
            cur.execute("SELECT payload FROM reports ORDER BY created_at DESC LIMIT ?", (limit,))
            return [ReportArtifact.model_validate_json(row["payload"]) for row in cur.fetchall()]

    def get_report(self, report_id: str) -> ReportArtifact | None:
        with self._cursor() as cur:
            cur.execute("SELECT payload FROM reports WHERE report_id=?", (report_id,))
            row = cur.fetchone()
            return ReportArtifact.model_validate_json(row["payload"]) if row else None

    # ------------------------------------------------------------ human review
    def save_review(self, review: HumanReviewRequest) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT OR REPLACE INTO reviews(review_id, run_id, status, created_at, resolved_at, payload)"
                " VALUES(?,?,?,?,?,?)",
                (
                    review.review_id,
                    review.run_id,
                    "resolved" if review.resolved_at else "pending",
                    review.created_at,
                    review.resolved_at,
                    review.model_dump_json(),
                ),
            )

    def list_reviews(self, status: str | None = None, limit: int = 100) -> list[HumanReviewRequest]:
        query = "SELECT payload FROM reviews"
        params: list[Any] = []
        if status:
            query += " WHERE status=?"
            params.append(status)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._cursor() as cur:
            cur.execute(query, params)
            return [HumanReviewRequest.model_validate_json(row["payload"]) for row in cur.fetchall()]

    def resolve_review(self, review_id: str) -> None:
        with self._cursor() as cur:
            cur.execute(
                "UPDATE reviews SET status='resolved', resolved_at=? WHERE review_id=?", (utc_now(), review_id)
            )

    def add_decision(self, decision: HumanDecision) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO decisions(run_id, review_id, created_at, payload) VALUES(?,?,?,?)",
                (decision.claim_id or "", decision.review_id, decision.created_at, decision.model_dump_json()),
            )

    def list_decisions(self, review_id: str) -> list[HumanDecision]:
        with self._cursor() as cur:
            cur.execute("SELECT payload FROM decisions WHERE review_id=? ORDER BY id", (review_id,))
            return [HumanDecision.model_validate_json(row["payload"]) for row in cur.fetchall()]

    # --------------------------------------------------------------------- misc
    def set_kv(self, key: str, value: Any) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT OR REPLACE INTO kv(key, value) VALUES(?,?)", (key, json.dumps(value, default=str))
            )

    def get_kv(self, key: str, default: Any = None) -> Any:
        with self._cursor() as cur:
            cur.execute("SELECT value FROM kv WHERE key=?", (key,))
            row = cur.fetchone()
            return json.loads(row["value"]) if row else default

    def stats(self) -> dict[str, int]:
        with self._cursor() as cur:
            def scalar(sql: str, params: tuple[Any, ...] = ()) -> int:
                cur.execute(sql, params)
                return int(cur.fetchone()[0])

            total_claims = scalar("SELECT COUNT(*) FROM claims")
            verified = scalar("SELECT COUNT(*) FROM claims WHERE verification IS NOT NULL AND verification LIKE '%\"status\":\"VERIFIED\"%'")
            return {
                "papers": scalar("SELECT COUNT(*) FROM papers"),
                "runs": scalar("SELECT COUNT(*) FROM runs"),
                "completed_runs": scalar("SELECT COUNT(*) FROM runs WHERE status IN ('approved','completed')"),
                "evidence": scalar("SELECT COUNT(*) FROM evidence"),
                "claims": total_claims,
                "verified_claims": verified,
                "reports": scalar("SELECT COUNT(*) FROM reports"),
                "pending_reviews": scalar("SELECT COUNT(*) FROM reviews WHERE status='pending'"),
                "resolved_reviews": scalar("SELECT COUNT(*) FROM reviews WHERE status='resolved'"),
            }
