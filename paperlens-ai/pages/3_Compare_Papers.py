"""Compare Papers: structured multi-paper comparison and demonstration scenarios."""

from __future__ import annotations

import streamlit as st

from components.demo import SCENARIOS, fixture_map, run_scenario
from components.results import (
    approved_claims,
    matrix_of,
    render_banners,
    render_findings,
    render_matrix,
    render_numeric_chart,
    render_routing,
    status_counts,
)
from components.runtime import manager, repository, session_id, store_run, workflow
from components.ui import disclosure_note, empty_state, page_header, synthetic_badge
from rag.retriever import RESEARCH_DIMENSIONS
from schemas.models import ComparisonMatrix
from services.report_generator import matrix_to_csv, markdown_to_pdf

page_header("Compare papers", "Structured, evidence-grounded comparison with comparability warnings.")

mgr = manager()
repo = repository()
documents = [meta for meta in mgr.list_documents() if meta.status.value == "indexed"]
if len(documents) < 2:
    empty_state(
        "At least two indexed papers are required for a comparison.",
        "Load the sample documents in the Paper Library to get four controlled fixtures and any genuine papers.",
    )
    st.stop()

labels = {
    meta.paper_id: f"{meta.title[:75]}" + (" · synthetic" if meta.kind.value == "synthetic" else "")
    for meta in documents
}
papers_map = {meta.paper_id: meta for meta in documents}

tab_compare, tab_demo = st.tabs(["Custom comparison", "Demonstration scenarios"])

with tab_compare:
    with st.form("compare-form"):
        default_ids = list(labels.keys())[: min(3, len(labels))]
        selected = st.multiselect(
            "Papers to compare",
            options=list(labels.keys()),
            default=default_ids,
            format_func=lambda value: labels[value],
        )
        dimension_labels = {key: label for key, label in RESEARCH_DIMENSIONS.items()}
        default_dimensions = [
            key for key in ["objective", "methodology", "dataset", "experimental_setup", "evaluation_metrics", "reported_results", "limitations"]
        ]
        dimensions = st.multiselect(
            "Comparison dimensions",
            options=list(dimension_labels.keys()),
            default=default_dimensions,
            format_func=lambda value: dimension_labels[value],
        )
        query = st.text_area(
            "Comparison instructions",
            value=(
                "Compare the selected papers' objectives, methods, datasets, experimental setups, evaluation "
                "metrics and reported results, and flag any result that cannot be directly compared."
            ),
            height=90,
        )
        submitted = st.form_submit_button("Run comparison", type="primary")

    if submitted:
        if len(selected) < 1 or len(query.strip()) < 5:
            st.error("Select at least one paper and provide comparison instructions.")
        else:
            with st.spinner("Running the four-agent workflow…"):
                state = workflow().run(
                    query=query,
                    paper_ids=selected,
                    dimensions=dimensions,
                    session_id=session_id(),
                    mode="compare",
                )
            store_run(state)
            st.session_state["compare_state"] = state

with tab_demo:
    st.caption(
        "Every scenario runs the real workflow. Synthetic fixtures are clearly labelled as controlled "
        "demonstrations, not published findings."
    )
    for scenario in SCENARIOS.values():
        with st.container(border=True):
            left, right = st.columns([4, 1])
            left.markdown(f"**{scenario.name}**")
            left.caption(scenario.intent)
            left.caption(f"Expected: {scenario.expected}")
            if scenario.fault_injections:
                left.caption(f"Controlled fault injection: `{', '.join(scenario.fault_injections)}`")
            if right.button("Run", key=f"scenario-{scenario.key}", use_container_width=True):
                with st.spinner(f"Running {scenario.name}…"):
                    state, error = run_scenario(scenario.key, mgr, workflow(), session_id())
                if error:
                    st.error(error)
                elif state:
                    store_run(state)
                    st.session_state["compare_state"] = state
                    st.success(f"Scenario {scenario.key} finished with routing `{state.get('routing')}`.")

state = st.session_state.get("compare_state")
showing_persisted = False
if not state:
    # Fall back to the most recent persisted comparison so the page is useful after a reload.
    for run in repo.list_runs(limit=25):
        if run["mode"] == "compare":
            candidate = repo.get_run(run["run_id"])
            if candidate and candidate.get("state", {}).get("draft_claims"):
                state = candidate["state"]
                showing_persisted = True
                break
if not state:
    disclosure_note()
    st.stop()
if showing_persisted:
    st.caption(f"Showing the most recent persisted comparison (run `{state.get('run_id')}`).")

st.divider()
st.subheader("Comparison result")
render_banners(state)
counts = status_counts(state)
if counts["UNSUPPORTED"] or counts["CONTRADICTORY"]:
    st.info(
        f"{counts['UNSUPPORTED']} unsupported and {counts['CONTRADICTORY']} contradictory claim(s) were kept "
        "out of the verified findings — see 'Rejected or unresolved statements' below."
    )

selected_papers = {pid: papers_map[pid] for pid in state.get("selected_paper_ids", []) if pid in papers_map}
for meta in selected_papers.values():
    if meta.kind.value == "synthetic":
        st.markdown(synthetic_badge(meta), unsafe_allow_html=True)

st.subheader("Comparison matrix")
render_matrix(state, selected_papers)

st.subheader("Verified numerical results")
render_numeric_chart(state, selected_papers)

st.subheader("Findings")
render_findings(state)

if state.get("revision_history"):
    st.subheader("Revision history")
    for entry in state["revision_history"]:
        st.write(f"- Iteration {entry.get('iteration')}: {entry.get('reason', 'verification feedback')}")
        for instruction in entry.get("instructions", [])[:4]:
            st.caption(f"  · {instruction}")

st.subheader("Verification summary")
render_routing(state)

matrix = matrix_of(state)
report = state.get("final_report") or {}
left, right = st.columns(2)
if matrix.cells:
    left.download_button(
        "Download comparison matrix (CSV)",
        data=matrix_to_csv(matrix, selected_papers).encode("utf-8"),
        file_name=f"comparison_{state.get('run_id', 'run')}.csv",
        mime="text/csv",
        use_container_width=True,
    )
if report.get("markdown"):
    right.download_button(
        "Download report (Markdown)",
        data=report["markdown"].encode("utf-8"),
        file_name=f"report_{state.get('run_id', 'run')}.md",
        mime="text/markdown",
        use_container_width=True,
    )
    try:
        pdf = markdown_to_pdf(report["markdown"], report.get("title", "PaperLens report"))
        st.download_button(
            "Download report (PDF)",
            data=pdf,
            file_name=f"report_{state.get('run_id', 'run')}.pdf",
            mime="application/pdf",
        )
    except Exception as exc:  # pragma: no cover
        st.warning(f"PDF rendering failed: {exc}")

if report.get("provisional"):
    st.warning("This report is provisional because human review is unresolved.", icon="⏳")
disclosure_note()
