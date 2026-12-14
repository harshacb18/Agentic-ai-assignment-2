"""Research Assistant: evidence-grounded answers with citations."""

from __future__ import annotations

import streamlit as st

from components.results import (
    evidence_of,
    render_banners,
    render_findings,
    render_routing,
    status_counts,
)
from components.runtime import manager, repository, selected_run_id, session_id, store_run, workflow
from components.ui import disclosure_note, empty_state, page_header

page_header("Research assistant", "Ask a question; every substantive answer is verified before it is shown.")

mgr = manager()
repo = repository()
documents = [meta for meta in mgr.list_documents() if meta.status.value == "indexed"]

if not documents:
    empty_state("No indexed documents yet.", "Load the sample documents in the Paper Library first.")
    st.stop()

labels = {
    meta.paper_id: f"{meta.title[:75]}" + (" · synthetic" if meta.kind.value == "synthetic" else "")
    for meta in documents
}

SUGGESTIONS = [
    "What datasets and evaluation metrics do these studies use to detect network intrusions?",
    "Which detection methods are proposed, and how do their reported accuracies differ?",
    "What limitations do the selected papers report, and which comparisons are not directly comparable?",
    "Do any papers report results on the same dataset that could be compared directly?",
]

with st.form("assistant-form"):
    query = st.text_area(
        "Research question",
        value=st.session_state.get("assistant_query", SUGGESTIONS[0]),
        height=90,
        placeholder="e.g. Compare the detection methods and reported accuracy of the selected papers.",
    )
    st.caption("Suggested questions")
    suggestion_columns = st.columns(2)
    for index, suggestion in enumerate(SUGGESTIONS):
        if suggestion_columns[index % 2].button(suggestion, key=f"suggest-{index}", use_container_width=True):
            st.session_state["assistant_query"] = suggestion
            st.rerun()
    chosen = st.multiselect(
        "Papers to search",
        options=list(labels.keys()),
        default=list(labels.keys())[: min(3, len(labels))],
        format_func=lambda value: labels[value],
    )
    submitted = st.form_submit_button("Run agents", type="primary")

if submitted:
    if len(query.strip()) < 5:
        st.error("Please enter a research question (at least 5 characters).")
    elif not chosen:
        st.error("Select at least one paper.")
    else:
        with st.spinner("Running Retrieval → Analysis → Verification → Report…"):
            state = workflow().run(
                query=query,
                paper_ids=chosen,
                session_id=session_id(),
                mode="question",
            )
        store_run(state)
        history = st.session_state.setdefault("assistant_history", [])
        history.insert(0, {"query": query, "run_id": state.get("run_id")})
        st.session_state["assistant_history"] = history[:10]
        st.session_state["assistant_state"] = state

state = st.session_state.get("assistant_state")
if not state:
    st.info("Ask a question to run the four-agent workflow. Answers always include citations.")
    disclosure_note()
    st.stop()

render_banners(state)
counts = status_counts(state)
st.markdown(f"**Question:** {state.get('user_query', '')}")
st.markdown(
    f"{counts['VERIFIED']} verified · {counts['PARTIALLY_SUPPORTED']} partially supported · "
    f"{counts['NOT_COMPARABLE']} not comparable · {counts['UNSUPPORTED']} unsupported · "
    f"{counts['CONTRADICTORY']} contradictory"
)
if state.get("evidence_summary"):
    with st.expander("Evidence coverage", expanded=False):
        st.text(state["evidence_summary"])

render_findings(state)

st.subheader("Verification detail")
render_routing(state)
if state.get("contradictions"):
    st.error("Contradictory evidence detected:")
    for item in state["contradictions"]:
        st.write(f"- {item.get('description')}")
if state.get("retrieval_queries"):
    with st.expander("Retrieval queries used"):
        for item in state["retrieval_queries"]:
            st.write(f"- {item}")

with st.expander("Evidence explorer"):
    evidence = evidence_of(state)
    if not evidence:
        st.info("No evidence was retrieved.")
    for evidence_id, item in sorted(evidence.items()):
        st.markdown(
            f"**{evidence_id}** · {item.paper_title} · {item.page_ref}"
            + (f" · {item.section}" if item.section else "")
            + f" · score {item.score:.3f}"
        )
        st.markdown(f"> {item.passage[:800]}")

history = st.session_state.get("assistant_history", [])
if len(history) > 1:
    with st.expander("Conversation history"):
        for entry in history:
            st.write(f"- {entry['query']} — run `{entry['run_id']}`")

disclosure_note()
