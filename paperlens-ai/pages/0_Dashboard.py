"""PaperLens AI — dashboard page (rendered by the app.py router)."""

from __future__ import annotations

import streamlit as st

import pandas as pd  # noqa: E402

from components.demo import fixture_map  # noqa: E402
from components.runtime import llm_health, manager, repository, session_id  # noqa: E402
from components.ui import (  # noqa: E402
    disclosure_note,
    empty_state,
    inject_css,
    metric_row,
    page_header,
)

inject_css()
repo = repository()
mgr = manager()
health = llm_health()

page_header(
    "Research intelligence dashboard",
    "Multi-agent comparison of research papers with evidence-grounded verification.",
)

stats = repo.stats()
library = mgr.stats()

with st.sidebar:
    st.markdown("### PaperLens AI")
    st.caption("Read papers. Check every claim. ")
    st.caption("Multi-agent RAG · citation verification · human-in-the-loop")
    st.markdown(
        ("🟢" if health.get("ok") else "🟠")
        + f" **{health.get('provider')}** · `{health.get('model')}`"
    )
    st.caption(health.get("message", ""))
    st.divider()
    pending = stats.get("pending_reviews", 0)
    if pending:
        st.warning(f"{pending} human review request(s) pending", icon="⏳")
    st.caption(f"Embeddings: {library.get('embedder')}")

# ---------------------------------------------------------------- onboarding
if stats.get("papers", 0) == 0:
    st.markdown("### Start here")
    empty_state(
        "Your paper library is empty.",
        "Index the bundled synthetic fixtures to explore every demonstration, or upload your own PDFs in the "
        "Paper Library.",
    )
    column_a, column_b = st.columns([1, 2])
    if column_a.button("Load demonstration library", type="primary", use_container_width=True):
        with st.spinner("Indexing demonstration documents…"):
            mgr.load_samples()
            fixture_map(mgr)
        st.success("Demonstration library indexed.")
        st.rerun()
    column_b.info(
        "Genuine open-access papers are fetched with `python scripts/download_samples.py` "
        "(the repository does not redistribute third-party PDFs)."
    )
    st.stop()

metric_row(
    [
        (stats.get("papers", 0), "Indexed papers"),
        (library.get("chunks", 0), "Evidence chunks"),
        (stats.get("completed_runs", 0), "Completed analyses"),
        (stats.get("verified_claims", 0), "Verified claims"),
        (stats.get("pending_reviews", 0), "Pending reviews"),
    ]
)

st.write("")
left, right = st.columns([3, 2])

with left:
    st.subheader("Recent research activity")
    runs = repo.list_runs(limit=8)
    if not runs:
        empty_state("No analyses yet.", "Open Compare Papers or Research Assistant to run the agent workflow.")
    else:
        frame = pd.DataFrame(
            [
                {
                    "Run": run["run_id"].split("-")[-1],
                    "Research question": run["query"][:70],
                    "Status": run["status"],
                    "Revisions": run["revision_count"],
                    "Retrievals": run["retrieval_attempts"],
                    "Routing": run["routing"] or "—",
                    "Started": run["created_at"][:19].replace("T", " "),
                }
                for run in runs
            ]
        )
        st.dataframe(frame, use_container_width=True, hide_index=True)

with right:
    st.subheader("System status")
    settings_note = (
        "Workflow limits are configured in Settings: bounded revision and retrieval loops with escalation "
        "when the limits are reached."
    )
    st.markdown(
        f"""
- **LLM provider:** `{health.get('provider')}` → `{health.get('model')}`
- **Connection:** {"ready" if health.get("ok") else "not ready"} — {health.get("message", "")}
- **API key configured:** {"yes" if health.get("api_key_configured") else "not required / missing"}
- **Embedding backend:** `{library.get('embedder')}`
- **Indexed documents:** {library.get('indexed', 0)} indexed · {library.get('failed', 0)} failed
- **Document mix:** {library.get('genuine', 0)} open-access · {library.get('synthetic', 0)} synthetic fixtures · {library.get('user_upload', 0)} uploads
- **Reports generated:** {stats.get('reports', 0)}
"""
    )
    if library.get("embedding_warning"):
        st.warning(library["embedding_warning"])
    st.caption(settings_note)
    if st.button("Re-check provider connection", use_container_width=True):
        llm_health(force=True)
        st.rerun()

st.divider()
st.subheader("How the agents collaborate")
st.markdown(
    """
| Stage | Agent | What it does |
| --- | --- | --- |
| 1 | **Retrieval Agent** | Plans dimension-specific queries, retrieves and ranks passages separately from every selected paper |
| 2 | **Analysis Agent** | Builds a comparison of objectives, methods, datasets, metrics and results; every claim cites evidence IDs |
| 3 | **Verification Agent** | Independently resolves citations, checks numbers and comparability, detects contradictions, routes the run |
| 4 | **Report Agent** | Writes the report from verified claims only, separating published findings from interpretation |

Conditional routing sends failed claims back to the Analysis Agent (bounded revisions), requests targeted retrieval,
or escalates contradictory / unsupported evidence to a human reviewer. Every step is recorded in the Agent Activity page.
"""
)

st.subheader("Demonstration scenarios")
st.markdown(
    """
- **A — Successful comparison:** three studies, evidence from each, verified report.
- **B — Unsupported superiority claim:** rejected, corrected through the revision loop, re-verified.
- **C — Missing evidence:** targeted retrieval, no invented number, escalation.
- **D — Contradictory evidence:** both values preserved with citations, escalated.
- **E — Invalid citation:** rejected by the deterministic citation validator.

Run them from **Compare Papers → Demonstration scenarios**.
"""
)
disclosure_note()
st.caption(f"Session {session_id()} · data persisted under `data/` (SQLite + ChromaDB)")
