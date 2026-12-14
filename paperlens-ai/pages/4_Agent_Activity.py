"""Agent Activity: the real execution trace of the LangGraph workflow."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.results import load_state, render_routing, status_counts
from components.runtime import repository, selected_run_id
from components.ui import empty_state, metric_row, page_header

page_header("Agent activity", "Execution timeline, handoffs, verification decisions and routing.")

repo = repository()
run_id = selected_run_id()
if not run_id:
    empty_state("No workflow has run yet.", "Start a comparison or ask the research assistant a question.")
    st.stop()

state = load_state(repo, run_id) or {}
logs = repo.list_logs(run_id)
record = repo.get_run(run_id) or {}

counts = status_counts(state)
metric_row(
    [
        (str(record.get("status", "unknown")).title(), "Workflow status"),
        (len(logs), "Agent events"),
        (len(state.get("evidence", [])), "Evidence passages"),
    ]
)
metric_row(
    [
        (state.get("revision_count", 0), "Revision cycles"),
        (state.get("retrieval_attempt_count", 0), "Retrieval attempts"),
        (str(state.get("routing", record.get("routing") or "—")).replace("_", " ").title(), "Routing"),
    ]
)

st.caption(
    f"Question: **{state.get('user_query', record.get('query', ''))}** · started {state.get('started_at', record.get('created_at', ''))}"
)
if state.get("provisional") or record.get("status") == "awaiting_human_review":
    st.warning("Workflow paused / provisional: at least one issue was escalated to human review.", icon="⏳")
if state.get("integrity"):
    integrity = state["integrity"]
    if integrity.get("passed"):
        st.success(f"Final integrity check passed ({integrity.get('citations_checked', 0)} citations resolved).")
    else:
        st.error("Final integrity check failed: " + "; ".join(integrity.get("notes", [])))

st.subheader("Execution timeline")
if not logs:
    st.info("No agent events recorded for this run.")
for log in logs:
    css = {"success": "ok", "warning": "warn", "failed": "fail"}.get(log.status, "")
    st.markdown(
        f'<div class="sl-log {css}">'
        f'<strong>{log.agent}</strong> · {log.status.upper()} · {log.duration_ms} ms'
        + (f' · routing <code>{log.routing_decision}</code>' if log.routing_decision else "")
        + (f' · revision {log.revision_count}' if log.revision_count else "")
        + f'<div class="sl-muted">{log.input_summary}</div>'
        f"<div>{log.output_summary}</div>"
        + (f'<div class="sl-muted">{len(log.evidence_ids)} evidence id(s) referenced</div>' if log.evidence_ids else "")
        + "</div>",
        unsafe_allow_html=True,
    )
    if log.details:
        with st.expander(f"{log.agent} details", expanded=False):
            st.json(log.details, expanded=False)

st.subheader("Agent handoff summary")
if logs:
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Agent": log.agent,
                    "Status": log.status,
                    "Duration (ms)": log.duration_ms,
                    "Input": log.input_summary,
                    "Output": log.output_summary,
                    "Routing": log.routing_decision or "—",
                }
                for log in logs
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )

st.subheader("Verification decisions")
render_routing(state)
if state.get("verification"):
    verifications = state["verification"].get("verifications", [])
    if verifications:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Claim": item["claim_id"],
                        "Status": item["status"],
                        "Recommended action": item["recommended_action"],
                        "Checks": ", ".join(item.get("checks", [])),
                        "Reason": item["reason"],
                    }
                    for item in verifications
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )

if state.get("revision_history"):
    st.subheader("Revision attempts")
    for entry in state["revision_history"]:
        st.markdown(f"**Iteration {entry.get('iteration')}** — {entry.get('reason', '')}")
        for instruction in entry.get("instructions", []):
            st.caption(f"· {instruction}")

if state.get("contradictions"):
    st.subheader("Contradictions")
    for item in state["contradictions"]:
        st.error(item.get("description", ""))
        st.caption("Evidence preserved: " + ", ".join(item.get("evidence_ids", [])))

st.caption(
    "Timeline entries are read from the run's persisted agent logs — nothing on this page is simulated."
)
