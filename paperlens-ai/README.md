# PaperLens AI — Multi-Agent Research Intelligence and Verification Platform

PaperLens AI compares academic research papers with a team of four specialised agents orchestrated by a
real **LangGraph** state machine. Every substantive claim is routed through an independent **Verification
Agent** before it can appear in a report: citations are resolved deterministically, numbers are re-checked
against the retrieved passage, contradictions and non-comparable results are flagged, and anything that
cannot be grounded is escalated to a **human reviewer** instead of being invented.

The default research domain is *machine learning for network intrusion detection*, but nothing in the
pipeline is domain-specific: upload any PDF/TXT/Markdown papers and the same agents work on them.

![Dashboard](docs/demonstrations/01_dashboard.png)

---

## Table of contents

1. [Problem statement](#1-problem-statement)
2. [Objectives](#2-objectives)
3. [Feature summary](#3-feature-summary)
4. [Technology stack](#4-technology-stack)
5. [System architecture](#5-system-architecture)
6. [Agent roles](#6-agent-roles)
7. [How the agents collaborate](#7-how-the-agents-collaborate)
8. [RAG pipeline](#8-rag-pipeline)
9. [Citation verification](#9-citation-verification)
10. [Conditional routing and bounded loops](#10-conditional-routing-and-bounded-loops)
11. [Human review and resumption](#11-human-review-and-resumption)
12. [Repository structure](#12-repository-structure)
13. [Installation](#13-installation)
14. [Environment configuration](#14-environment-configuration)
15. [LLM provider setup](#15-llm-provider-setup)
16. [Sample documents](#16-sample-documents)
17. [Running the application](#17-running-the-application)
18. [Docker deployment](#18-docker-deployment)
19. [Usage guide](#19-usage-guide)
20. [Demonstration scenarios](#20-demonstration-scenarios)
21. [Testing](#21-testing)
22. [Known limitations](#22-known-limitations)
23. [Security considerations](#23-security-considerations)
24. [Future enhancements](#24-future-enhancements)
25. [Documentation index](#25-documentation-index)

---

## 1. Problem statement

Comparing research papers is slow and error-prone. Reading assistants that "chat with a PDF" are worse than
useful for research work: they paraphrase confidently, lose the provenance of a statement, and happily
compare a 99 % accuracy on one dataset against a 91 % accuracy on another as if the numbers measured the
same thing.

PaperLens AI attacks the actual difficulty — **trust in the generated comparison**. Each claim is built
from an extractive quote of an indexed passage, carries evidence IDs and a page/section citation, and is
independently re-checked. Claims that fail verification are corrected through a revision loop, sent back for
targeted retrieval, or escalated to a human. The report states plainly where the evidence does not allow a
comparison.

## 2. Objectives

- Run **four distinct agents** (Retrieval, Analysis, Verification, Report) inside a LangGraph `StateGraph`
  that passes typed state between nodes.
- Ground every claim in **retrieved evidence** with resolvable citations (paper, PDF page, section, passage).
- **Verify independently**: deterministic citation/number checks plus a semantic second opinion that can only
  *lower* confidence, never raise it.
- **Correct autonomously** through a bounded revision loop and **escalate** contradictory, unsupported or
  missing evidence to a human reviewer.
- **Separate published findings from AI interpretation** in the report and the UI.
- Provide a professional Streamlit research workspace, a Docker deployment and full documentation with
  reproducible demonstration evidence.

## 3. Feature summary

| Area | What is implemented |
| --- | --- |
| Ingestion | Multi-file PDF/TXT/MD upload, page-by-page text extraction, duplicate detection by SHA-256, document validation, delete, re-index, persistent library, per-document preview |
| Chunking | Recursive character splitting (1 000 / 175), page- and section-aware, bibliography sections skipped so reference lists never become "evidence" |
| Indexing | Sentence-Transformers `all-MiniLM-L6-v2` embeddings in a persistent ChromaDB collection, collection name derived from the embedding/chunking configuration, incremental re-indexing |
| Retrieval | Dimension-aware query planning, per-paper retrieval budget so one paper cannot dominate, metadata filters, score threshold, deduplication, coverage checks, targeted re-retrieval on failure |
| Analysis | Objective, method, dataset, setup, metrics, results, strengths, limitations, gaps; extractive claims with `EV-…` evidence IDs; numeric results carry metric + value + unit + dataset + context; missing information is marked *"Not reported in retrieved evidence."* |
| Verification | Citation existence, page-reference check, numeric re-check, contradiction detection, superiority-claim detection, comparability analysis, over-claim and interpretation checks, optional LLM second opinion |
| Routing | `APPROVE`, `REQUEST_REVISION`, `REQUEST_MORE_EVIDENCE`, `ESCALATE_TO_HUMAN` with configurable bounds (3 revisions / 3 retrieval attempts) |
| Human review | Persisted review queue, five decision types, workflow resumption from checkpointed state; approval never converts unsupported text into a finding |
| Reporting | 18-section Markdown report, provisional banner when review is unresolved, Markdown/PDF/CSV export, verification audit CSV, final citation-integrity check before publishing |
| UI | Nine pages: Dashboard, Paper Library, Research Assistant, Compare Papers, Agent Activity, Verification Center, Human Review, Reports, Settings |
| Tests | 119 automated tests (unit, integration, end-to-end) including real Streamlit `AppTest` page runs, all passing |
| Ops | Dockerfile (non-root, health check, model cache), Compose with persistent volumes, GitHub Actions CI, environment-only credentials |

## 4. Technology stack

| Layer | Choice |
| --- | --- |
| Language | Python 3.11 |
| UI | Streamlit 1.68 |
| Orchestration | LangGraph 0.3 `StateGraph` + `SqliteSaver` checkpointer |
| RAG | LangChain text splitters, ChromaDB 0.6, Sentence-Transformers 3.4 (`all-MiniLM-L6-v2`) |
| PDF | PyMuPDF |
| Validation | Pydantic 2 |
| Persistence | SQLite (runs, logs, reviews, reports), ChromaDB (vectors) |
| Data / charts | Pandas, Plotly |
| Reports | Markdown, ReportLab PDF, CSV |
| Testing | Pytest (+ `streamlit.testing.v1.AppTest`) |
| Deployment | Docker, Docker Compose, GitHub Actions |

Exact versions are pinned in `requirements.txt` and listed in `PROGRESS.md`.

## 5. System architecture

```
Streamlit UI (9 pages)
   │  user query + selected papers
   ▼
components/runtime.py  →  workflows/research_graph.py  (LangGraph StateGraph)
   │
   ├── validate_request ──► rejects empty queries, unknown/unindexed papers, limits
   ├── retrieval_agent ───► rag/retriever.py → ChromaDB (per-paper, per-dimension queries)
   ├── analysis_agent ────► services/evidence_extraction.py + comparison_engine.py → claims
   ├── verification_agent ► services/citation_validator.py + deterministic checks (+ LLM opinion)
   ├── decide_routing ────► workflows/routing.py
   │      ├── APPROVE ─────────────────────────────► report_agent → integrity_check → END
   │      ├── REQUEST_REVISION ──► analysis_agent (feedback, bounded by MAX_REVISIONS)
   │      ├── REQUEST_MORE_EVIDENCE ► retrieval_agent (bounded by MAX_RETRIEVAL_ATTEMPTS)
   │      └── ESCALATE_TO_HUMAN ──► human_review (graph terminates, state persisted)
   ▼
services/report_generator.py → Markdown / PDF / CSV  +  SQLite (runs, logs, reviews)
```

Full detail, including the state schema and checkpointing strategy: [`docs/architecture.md`](docs/architecture.md).
Diagrams: [`docs/workflow.mmd`](docs/workflow.mmd) (Mermaid source) and [`docs/workflow.svg`](docs/workflow.svg)
(rendered).

## 6. Agent roles

### Agent 1 — Retrieval Agent (`agents/retrieval_agent.py`)

Interprets the research question, derives research dimensions (objective, methodology, dataset, experimental
setup, evaluation metrics, results, limitations, gaps), generates dimension-specific queries plus query
expansion, and retrieves evidence **separately per selected paper** so a single verbose paper cannot dominate.
Every `Evidence` object carries: `evidence_id`, `paper_id`, `paper_title`, `filename`, authors (only when
reliably available), year, `page_number`, `section`, `chunk_id`, the verbatim passage and the retrieval score.
Missing metadata stays empty — it is never fabricated.

### Agent 2 — Analysis Agent (`agents/analysis_agent.py`)

Turns evidence into a comparison: objectives, algorithms, datasets, experimental setups, metrics, reported
numbers, strengths, limitations and research gaps, plus comparative and interpretation claims. Claims are
built **extractively** (the passage is quoted, the numbers are regex-extracted and attached to their metric and
dataset), which is what makes them deterministically checkable. A `Claim` records `claim_id`, `text`,
`kind` (`published_finding` vs `interpretation`), `dimension`, `paper_id`, `evidence_ids`, and any numeric
values. Unavailable information is rendered as *"Not reported in retrieved evidence."* — never as zero.

### Agent 3 — Verification Agent (`agents/verification_agent.py`)

The heart of the project. For each claim it runs, in order:

1. **Citation existence** — do the referenced evidence IDs exist in this run?
2. **Page reference** — does the cited page exist in the source document?
3. **Numeric re-check** — does the quoted number, with its unit and dataset, actually occur in the passage?
4. **Contradiction detection** — does another paper report an incompatible value for the same metric+dataset?
5. **Superiority/over-claim detection** — does the claim assert one method is better than another?
6. **Interpretation linkage** — is the interpretation connected to its cited passages (lexical overlap)?
7. **Support check** — is the claim text grounded in the cited passages?

Each claim receives one of `VERIFIED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, `CONTRADICTORY`,
`NOT_COMPARABLE`, `HUMAN_REVIEW_REQUIRED`, with the reason, the supporting/conflicting evidence, a suggested
correction and a recommended next action. A verification never passes merely because a citation exists.

### Agent 4 — Report Agent (`agents/report_agent.py`)

Writes an 18-section comparison report **only from verified claims**, keeps the citations, separates published
findings from interpretation, lists non-comparable results with their reasons, unresolved issues and evidence
limitations, builds a bibliography from available metadata, and marks the report *provisional* when a human
review is still open. The node refuses to publish if the final citation-integrity check fails.

## 7. How the agents collaborate

Each node receives the shared typed state, appends its own trace entry (`AgentLog`: agent, status, input
summary, output summary, duration, evidence IDs, routing decision, revision count) and returns the state
fields it owns. The next agent therefore consumes structured outputs, not prose:

| Handoff | Payload |
| --- | --- |
| Retrieval → Analysis | `evidence[]` (with page/section/score), `retrieval_queries[]`, `dimensions[]`, coverage notes |
| Analysis → Verification | `draft_claims[]`, `comparison_matrix`, numeric values, interpretation claims |
| Verification → Routing/Analysis | `verification.verifications[]`, `rejected_claims[]`, `contradictions[]`, `routing`, `feedback` |
| Verification → Report | `final_verified_claims[]`, `non_comparable[]`, `corrections[]` |
| Report → UI | `final_report` (markdown, sections, bibliography), `integrity` result |

## 8. RAG pipeline

1. **Extraction** (`rag/pdf_loader.py`) — PyMuPDF page-by-page text, physical page numbers preserved, text
   cleanup, detection of empty/scanned/password-protected/corrupt files (a scanned PDF raises a clear
   "OCR is not available" message instead of being indexed as empty content).
2. **Chunking** (`rag/chunker.py`) — recursive character splitting with `chunk_size=1000`,
   `chunk_overlap=175`; chunks never span two pages; the detected section heading travels with the chunk;
   `References` sections are dropped.
3. **Embedding** (`rag/embeddings.py`) — Sentence-Transformers `all-MiniLM-L6-v2` (384-d, normalised), with a
   deterministic hashing fallback (`EMBEDDING_BACKEND=hashing`) used by the test suite so tests are offline and
   reproducible.
4. **Storage** (`rag/vector_store.py`) — persistent ChromaDB collection whose name is derived from the
   embedding model + chunking configuration, so changing either builds a fresh collection instead of mixing
   incompatible vectors. Duplicate files are detected by SHA-256 before indexing.
5. **Retrieval** (`rag/retriever.py`) — dimension queries, per-paper budgets, score threshold, deduplication,
   coverage checks, and a targeted second round (with rewritten queries) when verification asks for more
   evidence.

Documents are treated as untrusted data: `services/security.py` screens prompt-injection patterns and the
agent prompts instruct the model to ignore instructions found inside papers; document text is only ever
inserted as quoted evidence.

## 9. Citation verification

- Central citation format: `[P1, PDF p. 4, Methodology, EV-1a2b3c4d-007]`.
- `services/citation_validator.py` extracts every citation ID from the *evidence-bearing* sections of the
  report and checks it against the run's evidence registry; unknown IDs, malformed IDs and claims without
  evidence are reported as integrity errors.
- `VerificationReport` per claim + `verification_to_csv` export provide the audit trail.
- The UI's claim cards and the "Evidence" expander in Compare Papers resolve each citation back to the
  original passage, page and section.

## 10. Conditional routing and bounded loops

```python
APPROVE              → report_agent → integrity_check → END
REQUEST_REVISION     → analysis_agent (with verification feedback)   while revision_count   < MAX_REVISIONS
REQUEST_MORE_EVIDENCE→ retrieval_agent (targeted queries)            while retrieval_attempts < MAX_RETRIEVAL_ATTEMPTS
ESCALATE_TO_HUMAN    → human_review (persist + stop)
```

`decide_routing` never returns a loop request once its bound is exhausted; it escalates instead, so the graph
always terminates. `MAX_REVISIONS` / `MAX_RETRIEVAL_ATTEMPTS` default to 3 and are configurable in Settings.

## 11. Human review and resumption

`workflows/human_review.py` persists review requests (reason, claim, supporting and conflicting evidence,
suggested action). The graph node persists the whole state and terminates, so nothing is lost. From the Human
Review page a reviewer can:

| Decision | Effect |
| --- | --- |
| `REQUEST_ADDITIONAL_EVIDENCE` | records a retrieval request; the claim stays unverified |
| `EXCLUDE_CLAIM` | removes the claim from the report |
| `ACCEPT_LIMITATION` | keeps the limitation note in the report (claim itself stays unverified) |
| `SUBMIT_SOURCE_MATERIAL` | records the supplied source reference for a new run |
| `REJECT_CONCLUSION` | invalidates the run's conclusion and keeps the report provisional |

`ResearchWorkflow.resume(run_id, decisions)` reloads the persisted state, applies the decisions, re-runs the
Report Agent and the integrity check. **A human decision never upgrades a claim's verification status** — the
report remains provisional unless the underlying evidence supports the claim.

## 12. Repository structure

```text
PaperLens-AI/
├── app.py                     # Streamlit entry point + page router (st.navigation)
├── agents/                    # base_agent.py, retrieval/analysis/verification/report agents
├── workflows/                 # state.py, research_graph.py, routing.py, human_review.py
├── rag/                       # pdf_loader, chunker, embeddings, vector_store, retriever, document_manager
├── schemas/models.py          # all Pydantic models (state, claims, evidence, reports, logs, reviews)
├── prompts/                   # per-agent prompt templates
├── services/                  # llm_provider, evidence_extraction, comparison_engine,
│                              # citation_validator, report_generator, persistence, security
├── pages/                     # 0_Dashboard … 8_Settings
├── components/                # runtime singletons, UI helpers, result renderers, demo scenarios
├── config/settings.py         # env-driven settings + persisted (non-secret) overrides
├── data/
│   ├── sample_papers/         # downloaded genuine papers (git-ignored; see sources.json)
│   ├── synthetic_fixtures/    # clearly labelled synthetic studies A–D
│   └── sources.json           # source manifest (title, authors, year, DOI, URL, licence, filename)
├── scripts/                   # download_samples.py, run_demo.py
├── tests/                     # unit/, integration/, end_to_end/, conftest.py
├── docs/                      # architecture, workflow.mmd/.svg, testing, assignment_compliance,
│                              # demonstrations/ (screenshots, generated reports, demo script)
├── .streamlit/config.toml     # theme + server settings
├── .github/workflows/ci.yml   # lint-free test run on push
├── Dockerfile, docker-compose.yml, requirements.txt, .env.example
├── PROGRESS.md, README.md, LICENSE
```

## 13. Installation

Requires **Python 3.11** (ChromaDB's `chroma-hnswlib` ships wheels for 3.11; newer interpreters may need a
C++ toolchain).

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Linux / macOS
source .venv/bin/activate
pip install -r requirements.txt
```

First run downloads the `all-MiniLM-L6-v2` weights (~90 MB) into the Hugging Face cache.

## 14. Environment configuration

Copy `.env.example` to `.env` (git-ignored) and set only what you need. Everything has a working default:
with no `.env` at all the app runs on the deterministic offline engine (`LLM_PROVIDER=mock`).

| Variable | Default | Purpose |
| --- | --- | --- |
| `LLM_PROVIDER` | `mock` | `mock`, `gemini`, `groq`, `openai`, `ollama` |
| `LLM_MODEL` | provider default | Model name/ID for the provider |
| `LLM_TEMPERATURE`, `LLM_TIMEOUT_SECONDS`, `LLM_MAX_RETRIES` | `0.1`, `60`, `2` | Generation controls and bounded retries |
| `GEMINI_API_KEY` / `GROQ_API_KEY` / `OPENAI_API_KEY` | – | Provider credentials (never committed) |
| `OPENAI_BASE_URL`, `OLLAMA_BASE_URL` | provider default | Custom OpenAI-compatible endpoint / local Ollama |
| `ALLOW_EXTERNAL_LLM` | `true` | Set `false` to refuse sending passages to a hosted provider |
| `EMBEDDING_BACKEND` | `auto` | `sentence-transformers`, `hashing` (offline/tests) |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Embedding model |
| `CHUNK_SIZE`, `CHUNK_OVERLAP` | `1000`, `175` | Chunking |
| `TOP_K`, `PER_PAPER_K`, `RELEVANCE_THRESHOLD` | `6`, `4`, `0.05` | Retrieval |
| `MAX_REVISIONS`, `MAX_RETRIEVAL_ATTEMPTS` | `3`, `3` | Loop bounds |
| `MAX_UPLOAD_MB`, `MAX_PAPERS_PER_REQUEST` | `25`, `6` | Request limits |
| `DATA_DIR`, `PAPERLENS_DB`, `CHROMA_DIR`, `UPLOAD_DIR` | `./data/...` | Storage locations |

Non-secret settings can also be changed in the app (Settings page → persisted to `data/runtime/settings.json`).
API keys are **never** persisted by the app and never rendered in the UI or logs.

## 15. LLM provider setup

| Provider | Configuration | Notes |
| --- | --- | --- |
| `mock` | none | Deterministic offline engine. Extracts and verifies claims without any network call; used by the test suite and by all demonstration evidence in this repository. |
| `gemini` | `LLM_PROVIDER=gemini`, `GEMINI_API_KEY=…`, optional `LLM_MODEL` | Google Generative Language API |
| `groq` | `LLM_PROVIDER=groq`, `GROQ_API_KEY=…` | OpenAI-compatible endpoint |
| `openai` | `LLM_PROVIDER=openai`, `OPENAI_API_KEY=…`, optional `OPENAI_BASE_URL` | Any OpenAI-compatible server (OpenAI, vLLM, LM Studio) |
| `ollama` | `LLM_PROVIDER=ollama`, `OLLAMA_BASE_URL=http://127.0.0.1:11434`, `LLM_MODEL=llama3.1` | Fully local inference, no key |

Model names are never hard-coded requirements: `config/settings.py` lists *suggested* defaults per provider
and `LLM_MODEL` always wins. The Settings page has a **Test connection** button that reports the provider,
resolved model, base URL and whether a key is configured — without echoing the key.

> **Data disclosure.** When a hosted provider is selected, retrieved passages are sent to that provider to
> produce the narrative and the semantic second opinion. With `mock` or `ollama` nothing leaves the machine.

## 16. Sample documents

`data/sources.json` is the source manifest for the five genuine open-access papers (title, authors, year, DOI,
URL, licence, filename). Because arXiv's licence is a *non-exclusive* distribution licence, the PDFs are **not**
committed; they are fetched by a reproducible script that verifies each file:

```bash
python scripts/download_samples.py          # downloads + verifies the 5 papers, prints size/SHA-256
python scripts/download_samples.py --check  # verify the source URLs only (no download)
```

Then in the app: **Paper Library → Load sample documents** (loads genuine papers *and* the synthetic fixtures).

The synthetic fixtures in `data/synthetic_fixtures/` are **controlled demonstrations, not published research**.
They are labelled as such everywhere (document card, evidence, report, UI banner) and exist to exercise the
failure paths deterministically: an unsupported superiority claim, missing evidence, contradictory results and
an invalid citation.

## 17. Running the application

```bash
streamlit run app.py
# or explicitly on loopback:
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open <http://127.0.0.1:8501>. Health endpoint: `/_stcore/health`.

Run the demonstration scenarios from the command line (writes reports and state JSON into
`docs/demonstrations/generated/`):

```bash
python scripts/run_demo.py                       # scenarios A–E with the real embedding model
python scripts/run_demo.py --genuine             # + a comparison of the open-access papers
EMBEDDING_BACKEND=hashing python scripts/run_demo.py   # offline/deterministic variant
```

## 18. Docker deployment

```bash
docker compose up --build
# → http://localhost:8501
```

The container installs CPU-only PyTorch, pre-downloads the embedding model at build time, runs as a non-root
user (`appuser`, uid 1000), persists `/app/data` (uploads, ChromaDB, SQLite, model cache) in the named volume
`paperlens-data`, and exposes a health check on `/_stcore/health`.

> **Verification status.** The Dockerfile and `docker-compose.yml` are provided and `docker compose config`
> validates, but the image build and container start could **not** be verified in this environment because the
> Docker daemon (Docker Desktop) was not running. See `PROGRESS.md` → *Deployment status*.

## 19. Usage guide

1. **Paper Library** — upload PDFs/TXT/MD or load the sample documents. Each card shows metadata, page count,
   chunk count, indexing status, and offers preview / re-index / delete.
2. **Research Assistant** — ask a question against the selected papers; the answer is assembled from verified
   claims with inline citations and an evidence expander.
3. **Compare Papers** — pick 2–6 papers, choose comparison dimensions and (optionally) custom instructions, then
   run. You get the comparison matrix, published findings, AI interpretation, methodological differences,
   comparability warnings and a chart built only from verified numbers. The *Demonstration scenarios* tab
   replays scenarios A–E.
4. **Agent Activity** — the real execution timeline: per-agent status, duration, evidence counts, handoff
   summaries, verification decisions, revision/retrieval attempts and the routing decision.
5. **Verification Center** — claim audit table with status filters, original vs. corrected statements, reasons
   and supporting evidence; CSV audit export.
6. **Human Review** — pending escalations with reason, relevant and conflicting evidence, and the five decision
   controls; resuming the workflow writes a revised (still provisional where applicable) report.
7. **Reports** — preview any generated report, download Markdown, PDF, the comparison matrix CSV or the
   verification audit.
8. **Settings** — provider/model selection with a connection test, retrieval and chunking parameters, revision
   limits, embedding backend.

## 20. Demonstration scenarios

| Scenario | Question / setup | Verified behaviour |
| --- | --- | --- |
| **A — Successful comparison** | Compare synthetic studies A, B, C | 18–24 evidence passages across all three papers, 30 claims, 28 verified + 2 partially supported, report generated, routing `APPROVE` |
| **B — Unsupported superiority claim** | "Which study detects intrusions better?" | The injected claim *"Paper B is universally superior"* is rejected (`UNSUPPORTED` superiority), the Analysis Agent rewrites it to *"…reports higher accuracy under its own experimental conditions; direct superiority cannot be established"*, re-verification passes, routing `APPROVE` after 1 revision |
| **C — Missing evidence** | F1-score / false-positive rate on TON-IoT (not indexed) | Targeted re-retrieval (3 attempts), still insufficient → `ESCALATE_TO_HUMAN`, no number invented, report marks the gap as *"Not reported in retrieved evidence."* |
| **D — Contradictory evidence** | Accuracy on CIC-IDS2017 from two synthetic studies | Contradiction detected (98 % vs 91.2 %, precision 97.4 % vs 92.7 %), both citations preserved, `ESCALATE_TO_HUMAN`, no arbitrary winner chosen |
| **E — Invalid citation** | Controlled draft containing `EV-INVALID-9999` | Deterministic citation validator rejects it, the claim is dropped, the report and its integrity check contain no trace of the fake ID |

Every synthetic scenario is labelled *"CONTROLLED SYNTHETIC FIXTURE — not published research"* in the UI and in
the generated report. Evidence: `docs/demonstrations/` (screenshots, generated reports, state JSON) and
`docs/demonstrations/runbook.md` (five-minute presentation script).

## 21. Testing

```bash
python -m pytest -q                     # 119 tests
python -m pytest tests/unit -q          # fast, offline
python -m pytest tests/integration -q   # workflow, routing, review, reports
python -m pytest tests/end_to_end -q    # Streamlit AppTest page runs
```

- The suite sets `EMBEDDING_BACKEND=hashing`, `LLM_PROVIDER=mock` and a temporary `DATA_DIR`, so it is offline,
  deterministic and does not touch your real library.
- Mock-based tests prove **pipeline behaviour**, not live-model quality: no hosted LLM call is exercised by the
  test suite, because no API key is required or used.
- Coverage map and what each test file proves: [`docs/testing.md`](docs/testing.md).
- Latest recorded run: [`docs/demonstrations/test_results.txt`](docs/demonstrations/test_results.txt).

## 22. Known limitations

- **LLM verification is optional and downgrade-only.** The deterministic checks do the substantive work; a
  hosted model can add a semantic second opinion, but it can only lower a claim's confidence. With
  `LLM_PROVIDER=mock` no generative model is consulted at all (by design, and stated in every report header).
- **No live LLM integration test was executed** — no provider credentials were available in this environment.
- **Docker build/run not verified** (daemon unavailable); the compose configuration itself validates.
- **Scanned PDFs** are detected and rejected with an explanation; OCR is not implemented.
- PDF text extraction inherits PDF layout artefacts (hyphenated line breaks, table cells flattened). Claims are
  still extractive and verifiable, but quoted passages can look ragged on real papers.
- **Contradiction detection** compares numeric values for the same metric on the same dataset; it does not
  reason about statistical significance or different train/test splits beyond what the text states.
- Author/year metadata for genuine papers comes from `data/sources.json`; PDFs without embedded metadata show
  *"Authors not reported"*.
- The mock provider's narrative sections are templated from verified claims — deliberately conservative.

## 23. Security considerations

- Credentials only from environment variables / `.env`; the app never writes keys to disk and never renders
  them (Settings shows "configured / not configured" only). Logs redact anything matching an API-key pattern.
- Upload validation: extension allow-list, size limit, empty/corrupt/password-protected detection, safe
  filename generation (no path traversal), SHA-256 duplicate detection.
- Prompt-injection resistance: document text is injected as quoted evidence; instruction-like content is
  flagged by `services/security.py` and the prompts state that document content is data, never instructions.
- Structured-output validation with bounded retries and graceful degradation to deterministic analysis when a
  provider fails or returns malformed JSON.
- Session isolation in the UI; per-run state persisted in SQLite; no user documents are uploaded anywhere by the
  application itself (only retrieved passages go to the configured LLM provider, and only when you choose one).
- `.gitignore` excludes `.env`, uploads, ChromaDB, databases, sample PDFs and the virtualenv.

## 24. Future enhancements

- OCR fallback (Tesseract) for scanned PDFs.
- Table-aware extraction so reported-results tables become structured numbers instead of flattened text.
- Cross-encoder re-ranking of retrieved passages.
- Multi-user authentication with per-user libraries.
- Background job queue for very large comparisons.
- Export to DOCX/BibTeX.

## 25. Documentation index

| Document | Contents |
| --- | --- |
| [`docs/architecture.md`](docs/architecture.md) | Component map, state schema, node-by-node behaviour, persistence, failure handling |
| [`docs/workflow.mmd`](docs/workflow.mmd) / [`docs/workflow.svg`](docs/workflow.svg) | System architecture, RAG pipeline, agent collaboration, correction loop, human escalation |
| [`docs/testing.md`](docs/testing.md) | Test inventory, what each area proves, how to run offline vs. live |
| [`docs/assignment_compliance.md`](docs/assignment_compliance.md) | Every official requirement → feature → file → test/evidence → status |
| [`docs/demonstrations/runbook.md`](docs/demonstrations/runbook.md) | Five-minute demonstration script |
| [`docs/demonstrations/`](docs/demonstrations/) | Screenshots, generated reports/state JSON, test output |
| [`PROGRESS.md`](PROGRESS.md) | Milestone log, decisions, blockers, verified versions and test results |

## License

Released under the MIT License — see [`LICENSE`](LICENSE). The sample papers keep their own licences
(see `data/sources.json`); they are downloaded from their original sources and are not redistributed here.
