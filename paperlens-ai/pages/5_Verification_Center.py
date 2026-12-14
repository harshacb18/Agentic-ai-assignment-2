"""Verification Center: every claim, its status, evidence and corrections."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.results import (
    claims_of,
    evidence_of,
    load_state,
    rejected_claims,
    render_routing,
    status_counts,
    verifications_of,
)
from components.runtime import repository, selected_run_id
from components.ui import (
    STATUS_LABELS,
    empty_state,
    page_header,
    render_claim_card,
    status_badge,
)
from schemas.models import VerificationStatus
from services.report_generator import verification_to_csv

page_header("Verification center", "Independent review of every claim: status, evidence and corrections.")

repo = repository()
run_id = selected_run_id(key="verification-run")
if not run_id:
    empty_state("No run to verify yet.", "Run a comparison or ask the research assistant a question.")
    st.stop()

state = load_state(repo, run_id) or {}
claims = claims_of(state)
verifications = verifications_of(state)
evidence = evidence_of(state)
if not claims:
    empty_state("This run produced no claims.", "That usually means retrieval found no usable evidence — see evidence limitations.")
    st.stop()

counts = status_counts(state)
st.caption(f"{len(claims)} claim(s) reviewed in this run.")
render_routing(state)

st.subheader("Claim audit")
frame = pd.DataFrame(
    [
        {
            "Claim": claim.claim_id,
            "Dimension": claim.dimension,
            "Kind": claim.kind.value,
            "Status": verifications[claim.claim_id].status.value if claim.claim_id in verifications else "REVIEW",
            "Evidence": ", ".join(claim.evidence_ids),
            "Statement": claim.text,
        }
        for claim in claims
    ]
)
status_filter = st.multiselect(
    "Filter by status",
    options=[status.value for status in VerificationStatus],
    default=[],
    format_func=lambda value: STATUS_LABELS.get(VerificationStatus(value), value),
)
if status_filter:
    frame = frame[frame["Status"].isin(status_filter)]
st.dataframe(frame, use_container_width=True, hide_index=True)

st.download_button(
    "Download verification audit (CSV)",
    data=verification_to_csv(verifications).encode("utf-8"),
    file_name=f"verification_audit_{run_id}.csv",
    mime="text/csv",
)

st.subheader("Original versus corrected statements")
corrected = [claim for claim in claims if claim.revised_from]
if not corrected:
    st.caption("No claim was corrected in this run.")
for claim in corrected:
    st.markdown(
        f"{status_badge(verifications[claim.claim_id].status)} "
        f"<span class='sl-muted'>corrected from <code>{claim.revised_from}</code></span>",
        unsafe_allow_html=True,
    )
    render_claim_card(claim, verifications.get(claim.claim_id), evidence, show_original=True)
    st.divider()

st.subheader("Rejected claims and reasons")
rejected = rejected_claims(state)
if not rejected:
    st.caption("No claim was rejected in this run.")
for claim, verdict in rejected:
    render_claim_card(claim, verdict, evidence, show_original=True)
    if verdict.conflicting_evidence_ids:
        st.error("Conflicting evidence: " + ", ".join(verdict.conflicting_evidence_ids))

st.subheader("Deterministic checks performed")
checks = sorted({check for verdict in verifications.values() for check in verdict.checks})
st.markdown("- " + "\n- ".join(checks) if checks else "No checks recorded.")

if state.get("not_comparable"):
    st.subheader("Not directly comparable findings")
    for item in state["not_comparable"]:
        st.markdown(f"- {item.get('text', '')}")
        st.caption(item.get("reason", ""))
