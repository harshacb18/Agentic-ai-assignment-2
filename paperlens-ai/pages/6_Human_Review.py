"""Human Review: escalate, decide and resume the paused workflow."""

from __future__ import annotations

import streamlit as st

from components.results import (
    evidence_of,
    load_state,
    render_findings,
    render_routing,
    status_counts,
    verifications_of,
)
from components.runtime import manager, repository, session_id, store_run, workflow
from components.ui import empty_state, metric_row, page_header
from schemas.models import HumanDecisionType, VerificationStatus
from workflows.human_review import DECISION_LABELS, HumanReviewService

page_header("Human review", "Escalated claims wait here. A human decision never converts unsupported text into a finding.")

repo = repository()
service = HumanReviewService(repo)
pending = service.pending()
resolved = [review for review in repo.list_reviews(limit=200) if review.resolved_at]

metric_row([(len(pending), "Pending reviews"), (len(resolved), "Resolved reviews")])

if not pending:
    empty_state(
        "Nothing waiting for review.",
        "Run Scenario C (missing evidence) or Scenario D (contradictory evidence) in Compare Papers to see escalation.",
    )
    st.stop()

labels = {
    review.review_id: f"{review.review_id} · {review.created_at[:19]} · {review.reason[:70]}"
    for review in pending
}
selected_review_id = st.selectbox("Review request", options=list(labels.keys()), format_func=lambda value: labels[value])
review = next(item for item in pending if item.review_id == selected_review_id)

state = load_state(repo, review.run_id) or {}
evidence = evidence_of(state)
record = repo.get_run(review.run_id) or {}

st.subheader("Review context")
st.markdown(
    f"**Status:** {review.status.value} · **Run:** `{review.run_id}` · **Workflow status:** {record.get('status', 'unknown')}"
)
st.markdown(f"**Reason for escalation:** {review.reason}")
if review.claim_text:
    st.markdown("**Original claim**")
    st.markdown(f"> {review.claim_text}")

st.markdown("**Relevant evidence**")
if not review.supporting_evidence_ids:
    st.caption("No supporting evidence was found for this claim.")
for evidence_id in review.supporting_evidence_ids:
    item = evidence.get(evidence_id)
    if not item:
        st.warning(f"{evidence_id} is not a resolvable evidence id.")
        continue
    st.markdown(f"**{evidence_id}** · {item.paper_title} · {item.page_ref}" + (f" · {item.section}" if item.section else ""))
    st.markdown(f"> {item.passage[:800]}")
if review.conflicting_evidence_ids:
    st.markdown("**Conflicting evidence**")
    for evidence_id in review.conflicting_evidence_ids:
        item = evidence.get(evidence_id)
        if item:
            st.markdown(f"**{evidence_id}** · {item.paper_title} · {item.page_ref}")
            st.markdown(f"> {item.passage[:800]}")

if state.get("contradictions"):
    st.markdown("**Detected contradictions**")
    for item in state["contradictions"]:
        st.error(item.get("description", ""))

st.subheader("Record a decision")
with st.form("decision-form"):
    action = st.selectbox(
        "Reviewer action",
        options=list(DECISION_LABELS.keys()),
        format_func=lambda value: DECISION_LABELS[value],
    )
    note = st.text_area(
        "Reviewer note (used for 'accept limitation' text and for additional-evidence queries)",
        placeholder="e.g. Accepted limitation: the papers use different datasets, so no ranking is possible.",
        height=90,
    )
    submit = st.form_submit_button("Record decision", type="primary")

if submit:
    service.record_decision(
        review_id=review.review_id,
        decision=action,
        note=note,
        claim_id=review.claim_id,
    )
    st.success("Decision recorded. Resume the workflow to regenerate the report.")

st.info(
    "Decisions: **request additional evidence** re-runs retrieval with your query; **exclude claim** removes it from "
    "the report; **accept limitation** records it as a documented limitation; **reject conclusion** keeps the report "
    "provisional; **submit source** should be paired with a new upload in the Paper Library, then resume.",
    icon="ℹ️",
)

st.subheader("Resume workflow")
mgr = manager()
all_decisions = service.decisions(review.run_id)
st.caption(f"{len(all_decisions)} decision(s) recorded for this run.")
if st.button("Resume workflow and regenerate report", type="primary"):
    with st.spinner("Resuming from the persisted workflow state…"):
        try:
            resumed = workflow().resume(
                run_id=review.run_id,
                decisions=repo.list_decisions(review.review_id),
            )
            store_run(resumed)
            st.session_state["resume_state"] = resumed
            st.success("Workflow resumed and report regenerated.")
        except Exception as exc:
            st.error(f"Resume failed: {exc}")

resumed = st.session_state.get("resume_state")
if resumed and resumed.get("run_id") == review.run_id:
    st.divider()
    st.subheader("Resumed result")
    counts = status_counts(resumed)
    st.markdown(
        f"{counts['VERIFIED']} verified · {counts['UNSUPPORTED']} unsupported · {counts['CONTRADICTORY']} contradictory"
    )
    render_routing(resumed)
    render_findings(resumed)
    report = resumed.get("final_report") or {}
    if report.get("markdown"):
        st.download_button(
            "Download regenerated report (Markdown)",
            data=report["markdown"].encode("utf-8"),
            file_name=f"report_resumed_{review.run_id}.md",
            mime="text/markdown",
        )

st.divider()
st.subheader("Resolved review history")
if not resolved:
    st.caption("No reviews have been resolved yet.")
for item in resolved[:10]:
    st.markdown(
        f"- `{item.review_id}` · run `{item.run_id}` · resolved {item.resolved_at} · {item.reason[:90]}"
    )
