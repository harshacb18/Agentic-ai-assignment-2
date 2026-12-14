# Demonstration runbook (five minutes)

Everything below is reproducible on a clean checkout. Recommended preparation: run
`python scripts/download_samples.py`, start the app, and load the sample documents **before** the session begins.

```bash
python -m venv .venv && .venv\Scripts\Activate.ps1        # Windows
pip install -r requirements.txt
python scripts/download_samples.py
streamlit run app.py
```

## 0:00 — 0:40 · Dashboard (`01_dashboard.png`)

- Point out: **9 indexed papers · 380 evidence chunks · verified claims · pending reviews**.
- The provider line says *deterministic offline engine — no network calls, no API key required*. Say explicitly
  that the whole demo therefore contains no hidden model magic; results come from retrieval + deterministic
  verification.
- Mention the data-handling note at the bottom: with `mock`/`ollama` nothing leaves the machine.

## 0:40 — 1:20 · Paper Library (`02_paper_library.png`)

- Five genuine open-access papers (arXiv: Kitsune 2018, LSTM+feature embedding 2019, ensemble on NSL-KDD 2020,
  UNSW-NB15 ensemble 2022, cross-dataset generalisation 2024) — each with DOI, source URL and licence.
- Four **synthetic** fixtures, visibly labelled *"CONTROLLED SYNTHETIC FIXTURE — not published research"*; they
  exist to force the failure paths.
- Show one card's page count / chunk count and the Preview button (page-level text).

## 1:20 — 2:20 · Compare Papers (`03_compare_papers.png`, `03b_compare_results.png`)

- The page already shows the last persisted comparison of the three genuine papers.
- Walk down the matrix: objective, method, dataset, setup, metrics, results, strengths, limitations, gaps.
- Show the **Comparability assessment**: *Evaluation metrics — Not directly comparable — "Different evaluation
  metrics are reported (F1-score, accuracy)…"*. This is the point of the project: no fake ranking.
- Show the chart, and say it is built only from verified numeric claims.

## 2:20 — 3:00 · Agent Activity (`04_agent_activity.png`)

- Timeline of real node executions with durations, evidence counts and summaries (Request Validator →
  Retrieval → Analysis → Verification → Integrity).
- Point at **Revision cycles 0 / Retrieval attempts 1 / Routing Approve** and note the bounds: 3 revisions and 3
  retrieval attempts, after which the workflow must escalate.

## 3:00 — 3:50 · Failure cases (Compare Papers → Demonstration scenarios)

1. **Scenario B — unsupported superiority.** Run it: the draft claim *"Paper B is universally superior"* is
   rejected, the Analysis Agent rewrites it to *"…reports higher accuracy under its own experimental conditions;
   direct superiority cannot be established"*, and re-verification approves it (`revision_count = 1`).
   Show the Verification Center card with original vs corrected text.
2. **Scenario D — contradictory evidence.** Two synthetic studies report 98 % vs 91.2 % accuracy on
   CIC-IDS2017: both citations preserved, routing `ESCALATE_TO_HUMAN`, no winner picked.
3. Optional: **Scenario C** (missing TON-IoT F1/FPR → escalation, no number invented, report says *"Not reported
   in retrieved evidence."*) and **Scenario E** (`EV-INVALID-9999` rejected by the deterministic validator and
   absent from the report).

## 3:50 — 4:30 · Human Review (`06_human_review.png`)

- Open a pending request: escalation reason, relevant evidence (or explicitly none), conflicting evidence.
- Demonstrate one decision, e.g. **Accept limitation** → resume → the report carries the limitation and stays
  provisional. Emphasise: approval never turns an unsupported claim into a finding.

## 4:30 — 5:00 · Reports + tests

- `07_reports.png`: 18-section report, provisional banner where applicable, Markdown/PDF/CSV downloads,
  verification audit export.
- Close with the test run: `python -m pytest -q` → **119 passed**, and the honest caveats: Docker build not
  executed (daemon unavailable), no live hosted-LLM run (no keys), Docker/compose files provided and validated.

## Talking points if asked

| Question | Answer |
| --- | --- |
| Why four agents? | Separation of duties: retrieval cannot phrase conclusions, analysis cannot certify them, verification has no incentive to approve, reporting cannot add claims. |
| What stops hallucination? | Claims are extractive; numbers are re-matched against the passage; citations are resolved by ID; anything ungrounded is escalated. |
| Is the LLM doing the verification? | No. Deterministic checks do the substantive work; a hosted model may only *lower* confidence. |
| Why mock by default? | Reproducible, free, offline demos and tests. Switching to Gemini/Groq/OpenAI/Ollama is one env var plus a key. |
| What if the papers really are comparable? | Then the matrix says "directly comparable" and the chart shows the shared metric; the classification is evidence-driven, not pessimistic. |

## Evidence index

| File | Content |
| --- | --- |
| `01_dashboard.png` | Dashboard with library, run history and system status |
| `02_paper_library.png` | Document cards, genuine vs synthetic labelling, upload panel |
| `03_compare_papers.png` | Comparison setup (papers, dimensions, instructions) |
| `03b_compare_results.png` | Matrix rows, comparability assessment, verified-results chart |
| `04_agent_activity.png` | Real execution timeline and run metrics |
| `05_verification_center.png` | Claim audit, status counts, routing decision |
| `06_human_review.png` | Pending escalation with reason and evidence |
| `07_reports.png` | Generated report preview and exports |
| `generated/scenarios_summary.json` | A–E results from the last full demo run |
| `generated/*_report.md`, `generated/*_state.json` | Full reports and workflow state per scenario |
| `test_results.txt` | Verbatim `pytest -q` output |
| `download_samples.txt` | Source download log with sizes and hashes |
