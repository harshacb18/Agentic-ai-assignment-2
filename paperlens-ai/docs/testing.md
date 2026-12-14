# ScholarLens AI — Testing

## 1. How the suite runs

```bash
python -m pytest -q                    # everything (119 tests)
python -m pytest tests/unit -q         # pure logic, no workflow
python -m pytest tests/integration -q  # graph, agents, review, reports
python -m pytest tests/end_to_end -q   # Streamlit pages + CLI demo
```

`tests/conftest.py` sets, **before any project import**:

| Variable | Value | Why |
| --- | --- | --- |
| `DATA_DIR`, `UPLOAD_DIR`, `CHROMA_DIR`, `SCHOLARLENS_DB` | temporary directory | tests never touch the real library |
| `EMBEDDING_BACKEND` | `hashing` | deterministic, offline embeddings in milliseconds |
| `LLM_PROVIDER` | `mock` | no API key, no network, deterministic verdicts |

Because of those settings, the suite is reproducible on any machine and never spends API credits.

## 2. Test inventory

### Unit (`tests/unit/`)

| File | What it proves |
| --- | --- |
| `test_pdf_loader.py` | page-by-page extraction, physical page numbers preserved, empty/scanned/password-protected/corrupt handling, metadata extraction warnings |
| `test_chunker.py` | chunk size/overlap respected, chunks never cross pages, section headings carried, reference sections skipped, source metadata intact |
| `test_embeddings_store.py` | embedding dimensionality/normalisation, hashing fallback determinism, collection naming from embedding config, add/delete/rebuild, document-level filtering |
| `test_document_manager.py` | ingestion lifecycle, duplicate detection by hash, delete removes file + vectors, re-index, document preview, manifest metadata application |
| `test_retriever.py` | relevance threshold, per-paper budget (one paper cannot dominate), deduplication, metadata filtering, coverage checks, deterministic ordering |
| `test_citation_validator.py` | valid IDs accepted, unknown/malformed IDs rejected, findings-scoped scanning, claim without evidence flagged |
| `test_comparison_engine.py` | matrix dimensions populated, "Not reported in retrieved evidence." for gaps, comparability classification (direct/partial/not comparable/insufficient) with reasons, charts only from verified numbers |
| `test_report_generator.py` | all 18 sections present, citations preserved, provisional banner, PDF/CSV generation, Latin-1 normalisation of ligatures for ReportLab |
| `test_persistence.py` | runs/logs/reviews/reports round-trip, unknown run handling, state serialisation |
| `test_llm_provider.py` | provider selection, missing key → actionable error, timeout/retry bounds, malformed JSON → controlled failure, mock determinism |
| `test_security.py` | filename sanitisation, path traversal prevention, extension/size validation, prompt-injection screening, secret redaction in logs |
| `test_routing.py` | routing matrix: approve, revision, more evidence, escalate; bound exhaustion forces escalation; loop counters |

### Integration (`tests/integration/`)

| File | What it proves |
| --- | --- |
| `test_workflow_scenarios.py` | end-to-end runs of scenarios A–E: approval with citations, superiority claim rejected + corrected then re-verified, missing evidence escalation without invention, contradiction preserved with both citations, invalid citation rejected; final report integrity |
| `test_agent_contracts.py` | each agent's structured output validates against its schema; state passes between nodes (retrieval → analysis → verification → report); every claim carries evidence IDs; published findings and interpretation are separated |
| `test_human_review.py` | review request creation, all five decision types, exclusion removes claims from the report, accepted limitations surface in the report, resume from persisted state, unknown run raises, **a human decision cannot upgrade a claim's verification status** |

### End-to-end (`tests/end_to_end/`)

| File | What it proves |
| --- | --- |
| `test_streamlit_app.py` | every page (and the router `app.py`) starts under `streamlit.testing.v1.AppTest` without an exception; the dashboard renders metrics; the library lists documents |
| `test_cli_demo.py` | `scripts/run_demo.py` runs headless and writes its reports/state artefacts |

## 3. Requirement coverage

| Requirement | Test |
| --- | --- |
| PDF extraction + page metadata | `test_pdf_loader.py`, `test_chunker.py` |
| Duplicate detection, deletion, re-indexing | `test_document_manager.py` |
| Vector indexing + document filtering | `test_embeddings_store.py` |
| Evidence retrieval per paper | `test_retriever.py` |
| Citation validation | `test_citation_validator.py` |
| Agent structured outputs & handoffs | `test_agent_contracts.py` |
| Verification routing incl. bounds | `test_routing.py`, `test_workflow_scenarios.py` |
| Unsupported claim detection + correction | `test_workflow_scenarios.py` (scenario B) |
| Numerical claim validation | `test_workflow_scenarios.py` (numeric mismatch cases) |
| Contradiction handling | `test_workflow_scenarios.py` (scenario D) |
| Non-comparable results | `test_comparison_engine.py`, scenario A/B matrix assertions |
| Missing evidence escalation | `test_workflow_scenarios.py` (scenario C) |
| Human review escalation + resumption | `test_human_review.py` |
| Report generation (MD/PDF/CSV) | `test_report_generator.py` |
| Missing credentials, invalid LLM responses, API failure | `test_llm_provider.py` |
| Corrupted document handling | `test_pdf_loader.py`, `test_document_manager.py` |
| Streamlit startup | `test_streamlit_app.py` |

## 4. Latest recorded result

```
$ python -m pytest -q
119 passed, 1 warning in 38.65s
```

The single warning is LangChain's `allowed_objects` pending-deprecation notice from LangGraph's checkpoint
serializer (third-party). Verbatim output: [`demonstrations/test_results.txt`](demonstrations/test_results.txt).

## 5. Mock tests vs. live-model tests

- Everything in the repository runs on the **mock** provider. These tests prove pipeline behaviour, routing,
  determinism and safety properties — they do **not** measure the quality of any hosted language model.
- No live provider credentials were available while building this project, so **no live end-to-end LLM run was
  executed**. To run one: set `LLM_PROVIDER` + the matching key in `.env` and re-run
  `python -m pytest tests/integration -q -k scenario` (deterministic assertions still hold; narrative text will
  come from the model instead of the extractive engine).

## 6. UI inspection

The Streamlit application was also inspected manually in a real browser during development: pages were loaded,
the comparison matrix and verification views were rendered, and the screenshots in `docs/demonstrations/` were
captured from the running app. `AppTest` covers startup/render regressions; interaction paths
(uploads, running a comparison from the UI, submitting a review decision) are covered at the service/workflow
level rather than through browser automation.
