# ScholarLens AI — Architecture

This document describes the implementation as it exists in the repository: modules, the shared state, the
LangGraph workflow, the verification logic, persistence and failure handling.

## 1. Component map

```
┌──────────────────────────────── Streamlit UI (pages/) ────────────────────────────────┐
│ 0_Dashboard   1_Paper_Library  2_Research_Assistant  3_Compare_Papers  4_Agent_Activity │
│ 5_Verification_Center  6_Human_Review  7_Reports  8_Settings                            │
│        │  components/runtime.py  (singletons: settings, repository, document manager,   │
│        │                          workflow, session id, provider health)                │
│        ▼  components/results.py · components/ui.py · components/demo.py                 │
└──────────────────────────────────────────┬──────────────────────────────────────────────┘
                                           ▼
                             workflows/research_graph.py  (LangGraph StateGraph)
        ┌──────────────┬──────────────┬───────────────┬──────────────┬───────────────┐
        ▼              ▼              ▼               ▼              ▼               ▼
   validate_request  retrieval    analysis      verification   human_review     report → integrity
                     agent        agent         agent                            agent
        │              │              │               │              │               │
        ▼              ▼              ▼               ▼              ▼               ▼
   config/settings  rag/retriever  services/      services/      workflows/      services/
   schemas/models   rag/vector_    evidence_      citation_      human_review    report_generator
                    store          extraction     validator
                                   services/      agents/
                                   comparison_    verification_
                                   engine         agent
```

Supporting modules: `services/llm_provider.py` (provider abstraction), `services/persistence.py` (SQLite),
`services/security.py` (validation, sanitisation, injection screening), `rag/document_manager.py`
(ingestion lifecycle), `rag/pdf_loader.py`, `rag/chunker.py`, `rag/embeddings.py`.

## 2. Shared state (`workflows/state.py`)

`ResearchState` is a `TypedDict`; the full validated snapshot is mirrored in `schemas/models.py`
(`WorkflowSnapshot`). Fields, grouped:

| Group | Fields |
| --- | --- |
| Identity | `session_id`, `run_id`, `user_query`, `mode` |
| Request | `selected_paper_ids`, `research_dimensions` |
| Retrieval | `retrieval_queries`, `retrieval_requests`, `evidence`, `evidence_summary`, `insufficient_evidence` |
| Analysis | `draft_claims`, `comparison_matrix`, `analysis_summary` |
| Verification | `verification`, `verification_history`, `rejected_claims`, `corrected_claims`, `revision_instructions`, `revision_history`, `contradictions`, `not_comparable` |
| Human review | `human_review_requests`, `human_decisions`, `excluded_claim_ids`, `accepted_limitations`, `reviewer_notes` |
| Output | `final_verified_claims`, `final_report`, `report_markdown`, `integrity`, `evidence_limitations` |
| Control | `agent_logs`, `revision_count`, `retrieval_attempt_count`, `workflow_status`, `routing`, `errors`, `fault_injections`, `provisional`, `started_at`, `integrity_retry` |

Every LLM-produced structured payload is validated with a Pydantic model before it is stored; malformed
responses are retried a bounded number of times and then fall back to the deterministic path.

## 3. Graph

`ResearchWorkflow.build_graph()` registers seven nodes and this topology:

```
START → validate_request → (retrieval_agent | END)
retrieval_agent → analysis_agent
analysis_agent → verification_agent
verification_agent → decide_routing ──┬─ APPROVE ──────────────► report_agent → integrity_check → END
                                      ├─ REQUEST_REVISION ─────► analysis_agent
                                      ├─ REQUEST_MORE_EVIDENCE ► retrieval_agent
                                      └─ ESCALATE_TO_HUMAN ────► human_review → END
```

Node responsibilities:

| Node | Implementation | Returns |
| --- | --- | --- |
| `validate_request` | checks query length, paper IDs exist and are indexed, request limits, provider readiness | `workflow_status`, `errors`, `selected_paper_ids`, `research_dimensions` |
| `retrieval_agent` | dimension query planning, per-paper retrieval, dedup, coverage check; on retry uses `retrieval_requests` | `evidence`, `retrieval_queries`, `insufficient_evidence`, `retrieval_attempt_count` |
| `analysis_agent` | deterministic claim construction (+ interpretation/comparative claims), comparison matrix; on revision applies `revision_instructions` | `draft_claims`, `comparison_matrix`, `revision_count`, `corrected_claims` |
| `verification_agent` | full verification suite, routing inputs, contradiction and non-comparable sets | `verification`, `verification_history`, `rejected_claims`, `final_verified_claims`, `contradictions`, `not_comparable` |
| `human_review` | creates review requests, persists state, marks provisional | `human_review_requests`, `workflow_status = awaiting_human_review` |
| `report_agent` | builds the 18-section report from verified claims only | `final_report`, `report_markdown` |
| `integrity_check` | citation/claim integrity validation; one bounded rebuild attempt if it fails | `integrity`, `workflow_status` |

Loop bounds live in `config/settings.py` (`max_revisions`, `max_retrieval_attempts`, both default 3) and are
enforced inside `workflows/routing.py`: once a bound is exhausted the decision becomes `ESCALATE_TO_HUMAN`, so
the graph cannot cycle forever.

## 4. Verification logic (`agents/verification_agent.py`)

Order matters — cheap deterministic checks run before semantic ones, and any deterministic failure keeps its
verdict even if the LLM disagrees:

1. `verify_citation_exists` — evidence ID present in this run.
2. `verify_page_reference` — page number exists in the document's page count.
3. `verify_numbers` — every number in a `published_finding` claim must occur in its cited passage, with the
   metric/dataset context; missing numbers → `UNSUPPORTED` (with the offending value named).
4. `_find_contradictions` — same metric + same dataset, values differing beyond tolerance, attributed to
   distinct papers → `CONTRADICTORY`, both evidence IDs preserved.
5. superiority/over-claim detection — comparative language without a common evaluation basis →
   `UNSUPPORTED`, correction suggested.
6. interpretation linkage — lexical support of an interpretation claim against its evidence; below threshold →
   `UNSUPPORTED` (an interpretation may not float free of its evidence).
7. support check — claim text vs. cited passages → `VERIFIED` / `PARTIALLY_SUPPORTED`.
8. optional LLM second opinion — can only downgrade a deterministic verdict.

`ClaimVerification` stores `status`, `reason`, `original_text`, `suggested_correction`, `evidence_ids`,
`conflicting_evidence_ids` and `next_action`, which is what the Verification Center and the report render.

## 5. Persistence

| Store | Location | Contents |
| --- | --- | --- |
| SQLite | `data/scholarlens.db` | `documents`, `runs` (query, mode, status, routing, revision counts, state JSON), `agent_logs`, `review_decisions`, `reports` |
| ChromaDB | `data/chroma/` | chunk embeddings + metadata (paper id, page, section, chunk id) |
| Uploads | `data/uploads/` | original files under sanitised names |
| LangGraph checkpoints | `data/runtime/langgraph_checkpoints.db` | `SqliteSaver` thread checkpoints |
| Settings overrides | `data/runtime/settings.json` | non-secret preferences from the Settings page |

Human review pause is implemented as *graph termination at `human_review`* plus a persisted full state.
`ResearchWorkflow.resume(run_id, decisions)` rebuilds the state from SQLite, applies the decisions through
`HumanReviewService.apply_decisions`, and continues with the Report Agent → Integrity Check path. The
`SqliteSaver` checkpointer is wired in addition, so the same state is recoverable by thread id.

## 6. Failure handling

| Failure | Behaviour |
| --- | --- |
| Provider unreachable / timeout | bounded retries (`LLM_MAX_RETRIES`), then the deterministic engine produces the analysis; the report header records which engine was used |
| Malformed LLM JSON | schema validation, bounded retry, fallback to deterministic output; the error is logged in `errors` |
| Missing API key | `validate_request` blocks the run with an actionable message (Settings → Test connection) |
| Scanned/password-protected/corrupt PDF | ingestion fails with a specific message; the document is not indexed |
| Empty retrieval | `insufficient_evidence` → targeted retrieval → `ESCALATE_TO_HUMAN` (no invented result) |
| Integrity check failure | report is rebuilt once; a second failure marks the run failed rather than publishing |
| Unknown run / tampered state | schema validation raises a controlled error surfaced in the UI |

## 7. Determinism and testability

- `EMBEDDING_BACKEND=hashing` gives stable embeddings without network access.
- `LLM_PROVIDER=mock` returns deterministic verdicts that can never approve an unsupported claim.
- Evidence/claim IDs are derived from the run id, so a run is reproducible from its inputs.
- Retrieval ordering is fully determined by `(−score, chunk_id)`.
