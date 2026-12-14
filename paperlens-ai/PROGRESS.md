# PROGRESS — PaperLens AI

Milestone log for the Agentic AI final project. A milestone is only marked complete when its implementation
was executed and verified in this workspace.

## Status summary

| Milestone | Scope | Status | Evidence |
| --- | --- | --- | --- |
| M1 | Workspace inspection, initialization, dependencies | ✅ Complete | venv on Python 3.11.9, `requirements.txt` pinned, `pip install` log |
| M2 | Ingestion, metadata, persistent RAG indexing | ✅ Complete | 9 documents / 380 chunks indexed; `tests/unit/test_pdf_loader.py`, `test_chunker.py`, `test_document_manager.py`, `test_embeddings_store.py` |
| M3 | LLM provider abstraction + structured schemas | ✅ Complete | `services/llm_provider.py`, `schemas/models.py`, `tests/unit/test_llm_provider.py` |
| M4 | Four specialized agents | ✅ Complete | `agents/*`, `tests/integration/test_agent_contracts.py` |
| M5 | LangGraph orchestration, state, routing | ✅ Complete | `workflows/*`, `tests/unit/test_routing.py`, `test_workflow_scenarios.py`, `docs/workflow.svg` |
| M6 | Citation validation, correction loop, human review | ✅ Complete | scenarios B–E; `tests/integration/test_human_review.py` |
| M7 | Streamlit interface + agent activity | ✅ Complete | 9 pages; screenshots `01`–`07`; `tests/end_to_end/test_streamlit_app.py` |
| M8 | Comparison engine + report generation | ✅ Complete | `services/comparison_engine.py`, `services/report_generator.py`, `tests/unit/test_comparison_engine.py`, `test_report_generator.py` |
| M9 | Sample documents + reproducible demos | ✅ Complete | `data/sources.json`, `scripts/download_samples.py` (5 papers), `scripts/run_demo.py` (A–E + genuine comparison) |
| M10 | Automated + integration testing, debugging | ✅ Complete | `119 passed` (full suite), recorded in `docs/demonstrations/test_results.txt` |
| M11 | Docker packaging and deployment verification | ⚠️ Files complete, image **not built** | `Dockerfile`, `docker-compose.yml`, `docker compose config` valid; Docker daemon unavailable on this machine |
| M12 | Documentation, diagrams, submission prep | ✅ Complete | `README.md`, `docs/*`, 7 screenshots, generated reports, this file, LICENSE, CI workflow |

## Verified dependency versions

Resolved and exercised together on Windows, Python 3.11.9 (CPU only):

```
streamlit 1.68.0 · langgraph 0.3.34 · langgraph-checkpoint 2.1.2 · langgraph-checkpoint-sqlite 2.0.11
langchain-core 0.3.86 · langchain-text-splitters 0.3.11 · chromadb 0.6.3
sentence-transformers 3.4.1 · transformers 4.57.6 · torch 2.15.0 · numpy 2.4.6
pymupdf 1.28.2 · pydantic 2.14.4 · pandas 2.3.3 · plotly 6.9.0 · reportlab 4.5.1
requests 2.34.2 · python-dotenv 1.2.4 · pytest 8.4.2
```

Notes:

- **Python 3.11 is required in practice.** `chroma-hnswlib` (a ChromaDB dependency) publishes Windows wheels only
  up to cp311; on 3.12/3.13 the install fails with *"Microsoft Visual C++ 14.0 or greater is required"*. A local
  3.11 interpreter was installed for this project and the venv was created from it.
- Embeddings are computed locally with `all-MiniLM-L6-v2` (384-d). Tests use the deterministic `hashing` backend.

## Implementation decisions

1. **Claims are extractive, not generative.** Numbers are regex-extracted from the quoted passage and stored with
   metric, value, unit and dataset. This is what makes deterministic verification possible; the LLM only writes
   narrative and can add a *downgrade-only* semantic opinion.
2. **`mock` provider is the default.** Deterministic offline engine so the app, the demo and 119 tests run with no
   key and no cost. Hosted providers are configuration, not a requirement.
3. **Fault injection is inside the Analysis Agent, first pass only.** The unsupported superiority claim and the
   invalid evidence ID are inserted into the draft by the real agent, so the correction seen in scenario B/E is
   produced by the real verification+revision loop, not by the UI.
4. **Human review = graph termination + persisted state + `resume()`.** Simple, debuggable and robust; the
   LangGraph `SqliteSaver` checkpointer is also wired for thread-level recovery.
5. **Collection name derived from embedding config.** Switching embedding backend/model/chunking creates a new
   collection instead of mixing incompatible vectors; the library then flags documents as needing re-indexing.
6. **Bibliography is never evidence.** `References` sections are dropped at chunking time, after a real-paper
   comparison pulled citation lists into "algorithms" claims.
7. **Deterministic tie-breaking** in retrieval ordering (`-score, chunk_id`) so repeated runs are identical.

## Bugs found and fixed during the work

| Symptom | Root cause | Fix |
| --- | --- | --- |
| `'LoadedDocument' object has no attribute 'model_copy'` on genuine PDFs | dataclass treated as Pydantic model | `dataclasses.replace()` in `document_manager._apply_manifest_metadata` |
| Genuine-paper claims cited the bibliography | reference sections chunked as evidence | `ChunkerConfig.skip_sections = {"References"}` |
| PDF export crashed on ligatures (`ﬁ`, `ﬂ`) | ReportLab core fonts are Latin-1 only | normalise ligatures/smart quotes + `latin-1` encode in `report_generator.clean` |
| Stale `data/chroma` after switching embedder left 0 chunks but "indexed" papers | collection keyed by embedder config | `stats()["stale"]` detection + `reindex_all()` |
| Scenario D produced a single review, breaking the "accept limitation" test | contradiction reviews are de-duplicated per (metric, dataset, papers) | test now records exclusion and limitation on the same review + dedicated `test_decision_mapping_never_upgrades_claims` |
| Intermittent failure of the scenario-D test in a full run | equal retrieval scores ordered non-deterministically by Chroma | tie-break by `chunk_id` in `Retriever` |
| Sidebar showed the entry page as "app" | file-based multipage naming | `st.navigation` router in `app.py` with explicit titles/icons/url paths |
| Activity/verification metric tiles wrapped ("complet ed") | six tiles per row | split into two rows of three |

## Blockers and honest limitations

- **Docker daemon unavailable.** `docker info` → `failed to connect to the docker API at
  npipe:////./pipe/dockerDesktopLinuxEngine`. The Dockerfile and Compose file are complete and
  `docker compose config -q` validates, but **no image was built and no container was started** in this session.
- **No live LLM run.** No Gemini/Groq/OpenAI key and no Ollama server were available, so every run in
  `docs/demonstrations/` was produced by the deterministic engine. The provider path is unit-tested with mocked
  HTTP responses (timeouts, retries, malformed JSON, missing keys) but not against a live endpoint.
- **No public hosting.** The app runs at `http://127.0.0.1:8501`.

## Test results

```
$ python -m pytest -q
119 passed, 1 warning in 38.65s
```

The warning is a third-party LangChain pending-deprecation notice
(`allowed_objects` default in `langgraph.checkpoint.serde.jsonplus`).

Demo runs (`python scripts/run_demo.py --genuine`, sentence-transformers embeddings):

| Scenario | Routing | Revisions | Evidence | Claims |
| --- | --- | --- | --- | --- |
| A — successful comparison | APPROVE | 0 | 18 | 28 verified, 2 partial |
| B — unsupported superiority | APPROVE | 1 | 12 | 19 verified (correction applied) |
| C — missing evidence | ESCALATE_TO_HUMAN | 0 | 24 | 28 verified, 2 partial, 1 review |
| D — contradictory evidence | ESCALATE_TO_HUMAN | 0 | 10 | 18 verified, 2 contradictory, 1 unsupported |
| E — invalid citation | APPROVE | 1 | 12 | 18 verified (invalid ID rejected) |
| Genuine papers comparison | APPROVE | 0 | 22 | 26 verified, 1 partial |

## Deployment status

| Item | Status |
| --- | --- |
| `docker compose config` | valid |
| `docker build` | not executed (daemon unavailable) |
| `docker compose up` | not executed |
| Native run (`streamlit run app.py`) | executed; health `200` at `127.0.0.1:8501` |
| Public deployment | none |

## Repository state at handover

- No credentials, `.env` files, uploads, databases, ChromaDB data or sample PDFs are committed (see `.gitignore`).
- Screenshots and generated reports under `docs/demonstrations/` came from the running application.
- Git history created locally; nothing was pushed to any remote.
