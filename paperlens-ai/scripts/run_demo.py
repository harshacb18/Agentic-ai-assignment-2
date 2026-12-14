"""Run the demonstration scenarios headlessly and store execution evidence.

Usage:
    python scripts/run_demo.py                 # all scenarios A–E
    python scripts/run_demo.py --scenario B    # a single scenario
    python scripts/run_demo.py --hashing       # force the offline hashing embedder

Evidence is written to ``docs/demonstrations/generated`` (state summaries, agent logs,
reports). Nothing here is simulated: each scenario executes the real LangGraph workflow.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

OUTPUT_DIR = PROJECT_ROOT / "docs" / "demonstrations" / "generated"


def _summarise(state: dict) -> dict:
    verification = state.get("verification") or {}
    verifications = verification.get("verifications", [])
    return {
        "run_id": state.get("run_id"),
        "query": state.get("user_query"),
        "workflow_status": state.get("workflow_status"),
        "routing": state.get("routing"),
        "provisional": state.get("provisional"),
        "revision_count": state.get("revision_count"),
        "retrieval_attempts": state.get("retrieval_attempt_count"),
        "evidence_count": len(state.get("evidence", [])),
        "claims": len(state.get("draft_claims", [])),
        "status_counts": {
            status: sum(1 for item in verifications if item.get("status") == status)
            for status in {
                "VERIFIED",
                "PARTIALLY_SUPPORTED",
                "UNSUPPORTED",
                "CONTRADICTORY",
                "NOT_COMPARABLE",
                "HUMAN_REVIEW_REQUIRED",
            }
        },
        "rejected": [
            {
                "claim_id": item["claim_id"],
                "status": item["status"],
                "original": item.get("original_text"),
                "reason": item.get("reason"),
                "correction": item.get("suggested_correction"),
            }
            for item in verifications
            if item.get("status") in {"UNSUPPORTED", "CONTRADICTORY"}
        ],
        "corrected_claims": [
            {"claim_id": claim["claim_id"], "text": claim["text"], "revised_from": claim.get("revised_from")}
            for claim in state.get("corrected_claims", [])
        ],
        "contradictions": state.get("contradictions", []),
        "not_comparable": [item.get("reason") for item in state.get("not_comparable", [])],
        "human_reviews": [
            {"review_id": item["review_id"], "reason": item["reason"], "claim_id": item.get("claim_id")}
            for item in state.get("human_review_requests", [])
        ],
        "verification_history": [
            {
                "iteration": entry.get("iteration"),
                "routing": entry.get("routing"),
                "rejected": [
                    {
                        "claim_id": verdict["claim_id"],
                        "status": verdict["status"],
                        "original": verdict.get("original_text"),
                        "reason": verdict.get("reason"),
                        "correction": verdict.get("suggested_correction"),
                    }
                    for verdict in entry.get("verifications", [])
                    if verdict.get("status") in {"UNSUPPORTED", "CONTRADICTORY"}
                ],
            }
            for entry in state.get("verification_history", [])
        ],
        "integrity": state.get("integrity"),
        "report_id": (state.get("final_report") or {}).get("report_id"),
        "report_provisional": (state.get("final_report") or {}).get("provisional"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run PaperLens demonstration scenarios.")
    parser.add_argument("--scenario", default="all", help="A, B, C, D, E or all")
    parser.add_argument("--hashing", action="store_true", help="use the deterministic hashing embedder")
    parser.add_argument("--json", action="store_true", help="print the summary as JSON")
    parser.add_argument(
        "--genuine",
        action="store_true",
        help="also compare the three genuine open-access papers and store the evidence",
    )
    args = parser.parse_args()

    if args.hashing:
        os.environ["EMBEDDING_BACKEND"] = "hashing"

    from components.demo import SCENARIOS, fixture_map, run_scenario  # noqa: E402
    from config.settings import get_settings  # noqa: E402
    from rag.document_manager import DocumentManager  # noqa: E402
    from services.persistence import Repository  # noqa: E402
    from workflows.research_graph import ResearchWorkflow  # noqa: E402

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    settings = get_settings(reload=True)
    repo = Repository()
    manager = DocumentManager(settings=settings, repository=repo)
    workflow = ResearchWorkflow(settings=settings, manager=manager, repository=repo)

    print(f"Provider: {settings.llm_provider}:{settings.resolved_model}")
    print(f"Embedder: {manager.store.embedder.name}  Collection: {manager.store.collection_name}")
    mapping = fixture_map(manager)
    print(f"Synthetic fixtures indexed: {sorted(mapping)}  | chunks: {manager.store.count()}")

    keys = list(SCENARIOS) if args.scenario.lower() == "all" else [args.scenario.upper()]
    results = {}
    failures = 0
    for key in keys:
        if key not in SCENARIOS:
            print(f"[SKIP] unknown scenario {key}")
            continue
        scenario = SCENARIOS[key]
        print(f"\n=== {scenario.name} ===")
        started = time.perf_counter()
        state, error = run_scenario(key, manager, workflow, session_id=f"demo-{key.lower()}")
        duration = time.perf_counter() - started
        if error or not state:
            print(f"[FAIL] {error}")
            failures += 1
            continue
        summary = _summarise(state)
        summary["duration_seconds"] = round(duration, 2)
        results[key] = summary
        print(json.dumps({k: summary[k] for k in ("routing", "status_counts", "revision_count", "evidence_count")}, indent=2))
        if summary["rejected"]:
            print("Rejected claims:")
            for item in summary["rejected"]:
                print(f"  - [{item['status']}] {item['original'][:140]}")
                print(f"    reason: {item['reason'][:180]}")
        if summary["corrected_claims"]:
            print("Corrections applied:")
            for item in summary["corrected_claims"]:
                print(f"  - {item['text'][:160]}")
        if summary["contradictions"]:
            print("Contradictions:", [c["description"] for c in summary["contradictions"]])
        if summary["human_reviews"]:
            print("Human review requested:", [r["review_id"] for r in summary["human_reviews"]])

        (OUTPUT_DIR / f"scenario_{key}_state.json").write_text(
            json.dumps(state, indent=2, default=str), encoding="utf-8"
        )
        report = state.get("final_report") or {}
        if report.get("markdown"):
            (OUTPUT_DIR / f"scenario_{key}_report.md").write_text(report["markdown"], encoding="utf-8")

    if args.genuine:
        from schemas.models import PaperKind

        genuine = [meta.paper_id for meta in manager.list_documents() if meta.kind == PaperKind.GENUINE][:3]
        if genuine:
            print("\n=== Genuine open-access comparison ===")
            started = time.perf_counter()
            state = workflow.run(
                query=(
                    "Compare the intrusion detection methods and datasets of these open-access papers, "
                    "and state whether their reported results are directly comparable."
                ),
                paper_ids=genuine,
                session_id="demo-genuine",
                mode="compare",
            )
            summary = _summarise(state)
            summary["duration_seconds"] = round(time.perf_counter() - started, 2)
            results["genuine"] = summary
            print(json.dumps({k: summary[k] for k in ("routing", "status_counts", "evidence_count")}, indent=2))
            (OUTPUT_DIR / "genuine_comparison_state.json").write_text(
                json.dumps(state, indent=2, default=str), encoding="utf-8"
            )
            report = state.get("final_report") or {}
            if report.get("markdown"):
                (OUTPUT_DIR / "genuine_comparison_report.md").write_text(report["markdown"], encoding="utf-8")
        else:
            print("\n[SKIP] no genuine papers indexed — run scripts/download_samples.py first")

    (OUTPUT_DIR / "scenarios_summary.json").write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print(f"\nEvidence written to {OUTPUT_DIR}")
    if args.json:
        print(json.dumps(results, indent=2, default=str))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
